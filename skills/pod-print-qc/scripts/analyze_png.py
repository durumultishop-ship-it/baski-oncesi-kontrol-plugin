"""Read-only PNG POD inspection. Pillow + NumPy; no color management or resizing."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

MAX_PIXELS = 40_000_000
MAX_RUNS = 500_000


def components(mask, *, border_mask=False):
    """8-connected components via horizontal runs; inclusive pixel coordinates."""
    parents, runs = [], []

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    prev = []
    height, width = mask.shape
    for y, row in enumerate(mask):
        changes = np.diff(np.pad(row.astype(np.int8), (1, 1)))
        starts = np.flatnonzero(changes == 1)
        ends = np.flatnonzero(changes == -1) - 1
        current, p = [], 0
        for x0, x1 in zip(starts.tolist(), ends.tolist()):
            idx = len(parents)
            if idx >= MAX_RUNS:
                raise ValueError(f"Mask exceeds {MAX_RUNS} runs; analysis incomplete.")
            parents.append(idx)
            while p < len(prev) and prev[p][1] < x0 - 1:
                p += 1
            q = p
            while q < len(prev) and prev[q][0] <= x1 + 1:
                a, b = root(idx), root(prev[q][2])
                if a != b:
                    parents[max(a, b)] = min(a, b)
                q += 1
            runs.append((y, x0, x1, idx))
            current.append((x0, x1, idx))
        prev = current

    groups = {}
    for y, x0, x1, idx in runs:
        key = root(idx)
        if key not in groups:
            groups[key] = {"pixels": 0, "x_min": x0, "y_min": y,
                           "x_max": x1, "y_max": y, "sample_x": x0,
                           "sample_y": y, "touches_border": False}
        g = groups[key]
        g["pixels"] += x1 - x0 + 1
        g["x_min"] = min(g["x_min"], x0)
        g["x_max"] = max(g["x_max"], x1)
        g["y_max"] = y
        g["touches_border"] |= x0 == 0 or x1 == width - 1 or y in (0, height - 1)
    connected = None
    if border_mask:
        connected = np.zeros_like(mask)
        for y, x0, x1, idx in runs:
            if groups[root(idx)]["touches_border"]:
                connected[y, x0:x1 + 1] = True
    return list(groups.values()), connected


def sample_stats(mask, total):
    n = int(np.count_nonzero(mask))
    if not n:
        return {"pixels": 0, "percent_canvas": 0.0, "bbox_inclusive": None,
                "sample_xy": []}
    rows = np.flatnonzero(np.any(mask, axis=1))
    cols = np.flatnonzero(np.any(mask, axis=0))
    examples = []
    for y in rows:
        for x in np.flatnonzero(mask[y])[:8 - len(examples)]:
            examples.append([int(x), int(y)])
        if len(examples) == 8:
            break
    return {"pixels": n, "percent_canvas": n * 100.0 / total,
            "bbox_inclusive": [int(cols[0]), int(rows[0]), int(cols[-1]), int(rows[-1])],
            "sample_xy": examples}


def inspect_header(source):
    with source.open("rb") as f:
        header = f.read(33)
    if len(header) != 33 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError("An original PNG file is required.")
    width, height, depth, color_type = struct.unpack(">IIBB", header[16:26])
    if depth == 16:
        raise ValueError("16-bit PNG unsupported: no pixel analysis performed; no conversion applied.")
    if width * height > MAX_PIXELS:
        raise ValueError(f"Image exceeds {MAX_PIXELS} pixels; analysis not performed.")
    return width, height, depth, color_type


def file_hash(source):
    with source.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def analyze(input_path, output_path):
    source, output = Path(input_path).resolve(), Path(output_path).resolve()
    if output.exists():
        raise ValueError("Output directory must be new; no existing files will be overwritten.")
    width, height, depth, color_type = inspect_header(source)
    before = file_hash(source)
    with Image.open(source) as image:
        if image.format != "PNG" or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Only single-frame original PNG is supported; analysis not performed.")
        mode = image.mode
        explicit_alpha = "A" in image.getbands()
        trns = "transparency" in image.info
        rgba = np.array(image.convert("RGBA"), dtype=np.uint8)
    rgb, alpha = rgba[:, :, :3], rgba[:, :, 3]
    total = width * height
    visible = alpha > 0
    whiteish = np.all(rgb >= 245, axis=2)
    nearwhite = whiteish & np.any(rgb != 255, axis=2)
    offwhite_visible = nearwhite & visible

    # Pure white participates in the connectivity test, but never in the error mask.
    _, border_white = components(whiteish & visible, border_mask=True)
    background_candidates = offwhite_visible & border_white
    core = alpha >= 51
    core_neighborhood = np.asarray(
        Image.fromarray(core.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
    low1 = (alpha >= 1) & (alpha <= 10)
    low2 = (alpha >= 11) & (alpha <= 50)
    low = low1 | low2
    outside = low & ~core_neighborhood
    edge = low & core_neighborhood

    region_data = []
    for group_name, mask in (("off_white_visible", offwhite_visible),
                             ("alpha_1_10", low1), ("alpha_11_50", low2),
                             ("low_alpha_outside_core_neighborhood", outside)):
        groups, _ = components(mask)
        for i, g in enumerate(groups, 1):
            x, y = g["sample_x"], g["sample_y"]
            region_data.append({"group": group_name, "region_id": i, **g,
                                "sample_rgb": ",".join(str(int(v)) for v in rgb[y, x]),
                                "sample_alpha": int(alpha[y, x]),
                                "percent_canvas": g["pixels"] * 100.0 / total})

    # All near-white colors occupy only 11^3 possible bins. Include hidden RGB inventory.
    color_keys = ((rgb[:, :, 0][nearwhite].astype(np.int32) - 245) * 121
                  + (rgb[:, :, 1][nearwhite].astype(np.int32) - 245) * 11
                  + (rgb[:, :, 2][nearwhite].astype(np.int32) - 245))
    all_counts = np.bincount(color_keys, minlength=1331)
    visible_counts = np.bincount(color_keys[alpha[nearwhite] > 0], minlength=1331)
    colors = []
    for k in np.flatnonzero(all_counts):
        n, v = int(all_counts[k]), int(visible_counts[k])
        colors.append({"r": int(k // 121 + 245), "g": int(k % 121 // 11 + 245),
                       "b": int(k % 11 + 245), "pixels_all_alpha": n,
                       "percent_canvas": n * 100.0 / total,
                       "pixels_alpha_gt_0": v, "percent_canvas_alpha_gt_0": v * 100.0 / total,
                       "pixels_alpha_0": n - v})
    colors.sort(key=lambda c: (-c["pixels_all_alpha"], c["r"], c["g"], c["b"]))

    histogram = np.bincount(alpha.ravel(), minlength=256)
    result = {
        "analysis_complete": True,
        "source": {"filename": source.name, "sha256": before,
                   "width": width, "height": height, "total_pixels": total,
                   "original_mode": mode, "bit_depth": depth, "png_color_type": color_type,
                   "explicit_alpha_channel": explicit_alpha, "trns_transparency": trns,
                   "contains_transparent_pixels": bool(np.any(alpha < 255)),
                   "alpha_min": int(alpha.min()), "alpha_max": int(alpha.max()),
                   "color_management": "encoded samples; no ICC conversion"},
        "method": {"percent_denominator": "width * height",
                   "coordinates": "zero-based x,y; top-left origin; bbox ends inclusive",
                   "region_connectivity": 8, "core_alpha_min": 51,
                   "core_neighborhood": "Chebyshev distance <= 2 pixels",
                   "background_heuristic": "visible RGB channels >=245 connected to canvas border",
                   "hidden_alpha_formula": "round(clip(alpha / 5, 0, 1) * 255)",
                   "automatic_FAIL": False},
        "off_white": {"provisional_status": "WARNING" if np.any(offwhite_visible) else "PASS",
                      "all_near_white": sample_stats(nearwhite, total),
                      "visible_near_white": sample_stats(offwhite_visible, total),
                      "hidden_rgb_under_alpha_0": sample_stats(nearwhite & ~visible, total),
                      "background_candidates": sample_stats(background_candidates, total),
                      "distinct_near_white_colors": len(colors),
                      "colors_csv": "off_white_colors.csv"},
        "alpha": {"provisional_status": "WARNING" if np.any(outside) else "PASS",
                  "provisional_scope": "low-alpha residues outside the2px core neighborhood only",
                  "semi_transparent": sample_stats((alpha > 0) & (alpha < 255), total),
                  "binary_alpha_compatibility": "WARNING" if np.any((alpha > 0) & (alpha < 255)) else "PASS",
                  "histogram_0_to_255": histogram.tolist(),
                  "alpha_0": sample_stats(alpha == 0, total),
                  "alpha_1_10": sample_stats(low1, total),
                  "alpha_11_50": sample_stats(low2, total),
                  "alpha_51_254": sample_stats((alpha >= 51) & (alpha <= 254), total),
                  "alpha_255": sample_stats(alpha == 255, total),
                  "low_alpha_outside_core_neighborhood": sample_stats(outside, total),
                  "low_alpha_near_core_possible_antialiasing": sample_stats(edge, total),
                  "has_core": bool(np.any(core))},
        "regions_csv": "regions.csv",
        "diagnostics": ["01_off_white_detection.png", "02_alpha_channel.png",
                        "03_hidden_alpha_detection.png"],
        "limitations": ["Geometry cannot determine artistic intent; inspect original and diagnostics.",
                        "Near-white patches in enclosed backgrounds may not be highlighted red.",
                        "Core proximity can miss nearby residue or flag intentional wide gradients.",
                        "PASS is limited to these checks, not a guarantee of print quality.",
                        "Print risk depends on RIP, underbase, substrate and production settings."]}

    # Finish all computations before writing; create a dedicated new directory only.
    output.mkdir(parents=True, exist_ok=False)
    composite = Image.alpha_composite(Image.new("RGBA", (width, height), (180, 180, 180, 255)),
                                     Image.fromarray(rgba)).convert("RGB")
    evidence = np.array(composite)
    evidence[background_candidates] = [255, 0, 0]
    Image.fromarray(evidence).save(output / result["diagnostics"][0])
    Image.fromarray(alpha).save(output / result["diagnostics"][1])
    levels = np.minimum(alpha.astype(np.uint16) * 51, 255).astype(np.uint8)
    Image.fromarray(levels).save(output / result["diagnostics"][2])

    color_fields = ["r", "g", "b", "pixels_all_alpha", "percent_canvas",
                    "pixels_alpha_gt_0", "percent_canvas_alpha_gt_0", "pixels_alpha_0"]
    region_fields = ["group", "region_id", "pixels", "x_min", "y_min", "x_max", "y_max",
                     "sample_x", "sample_y", "touches_border", "sample_rgb", "sample_alpha",
                     "percent_canvas"]
    for filename, rows, fields in (("off_white_colors.csv", colors, color_fields),
                                    ("regions.csv", region_data, region_fields)):
        with (output / filename).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    after = file_hash(source)
    if after != before:
        raise ValueError("Source file changed during analysis; discard these diagnostic outputs.")
    result["source"]["sha256_after"] = after
    result["source"]["original_unchanged"] = True
    # The report is the completion marker, written last.
    (output / "report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = analyze(args.input, args.output)
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        parser.exit(2, f"Analysis incomplete: {exc}\n")
    print(json.dumps({"analysis_complete": True, "report": str(args.output.resolve() / "report.json"),
                      "off_white": result["off_white"]["provisional_status"],
                      "alpha": result["alpha"]["provisional_status"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()


