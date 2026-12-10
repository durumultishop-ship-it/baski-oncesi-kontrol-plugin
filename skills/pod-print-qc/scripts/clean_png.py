"""Selective POD cleanup to a new copy, with original and before/after QC retained."""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, PngImagePlugin

from analyze_png import analyze, file_hash, inspect_header, sample_stats


def read_mask(path, shape):
    if path is None:
        return None
    path = Path(path).resolve()
    inspect_header(path)
    with Image.open(path) as image:
        if image.format != "PNG" or image.n_frames != 1 or image.mode not in ("1", "L"):
            raise ValueError("Masks must be single-frame grayscale PNGs with values 0 or 255.")
        values = np.asarray(image.convert("L"))
    if values.shape != shape or np.any((values != 0) & (values != 255)):
        raise ValueError("Masks must match source dimensions and contain only 0 or 255.")
    return values == 255


def clean(input_path, output_path, *, alpha_mask=None, off_white_mask=None,
          off_white_action=None, preserve_alpha_effects=False, profile="preserve-edges"):
    """Default: remove alpha1..10 beyond2px of alpha>=51; explicit masks refine scope."""
    source, output = Path(input_path).resolve(), Path(output_path).resolve()
    if profile not in ("preserve-edges", "binary-alpha"):
        raise ValueError("Unknown profile; choose preserve-edges or binary-alpha.")
    if profile == "binary-alpha" and (preserve_alpha_effects or alpha_mask is not None):
        raise ValueError("Binary alpha cannot preserve partial alpha effects or restrict normalization to an alpha mask.")
    if output.exists():
        raise ValueError("Output directory must be new; original and previous outputs are preserved.")
    inspect_header(source)
    before_hash = file_hash(source)
    with Image.open(source) as image:
        if image.format != "PNG" or image.n_frames != 1:
            raise ValueError("Only single-frame original PNGs are supported.")
        rgba = np.array(image.convert("RGBA"), dtype=np.uint8)
        info = image.info.copy()
    icc = info.get("icc_profile")
    if icc and (len(icc) < 20 or icc[16:20] != b"RGB "):
        raise ValueError("Cleanup requires a compatible RGB ICC profile; non-RGB profiles are not converted.")
    rgb, alpha = rgba[:, :, :3], rgba[:, :, 3]
    total = alpha.size
    if profile == "binary-alpha" and np.any(alpha > 0) and not np.any(alpha >= 128):
        raise ValueError("Binary alpha would erase all visible artwork; review intentional transparency first.")
    nearby = np.asarray(Image.fromarray((alpha >= 51).astype(np.uint8) * 255)
                        .filter(ImageFilter.MaxFilter(5))) > 0
    eligible_alpha = (alpha >= 1) & (alpha <= 50) & ~nearby
    selected_alpha = read_mask(alpha_mask, alpha.shape)
    if selected_alpha is None:
        selected_alpha = eligible_alpha & (alpha <= 10)
        if np.any(selected_alpha) and not np.any(alpha >= 51) and not preserve_alpha_effects:
            raise ValueError("No alpha>=51 reference core; review intentional transparency before cleanup.")
        if preserve_alpha_effects:
            selected_alpha[:] = False
    elif np.any(selected_alpha & ~eligible_alpha):
        raise ValueError("Alpha mask may select only alpha1..50 outside the2px core neighborhood.")

    selected_white = read_mask(off_white_mask, alpha.shape)
    if selected_white is None:
        if off_white_action is not None:
            raise ValueError("An off-white action requires an explicit reviewed off-white mask.")
        selected_white = np.zeros_like(alpha, dtype=bool)
    else:
        if off_white_action not in ("transparent", "white"):
            raise ValueError("Off-white mask requires action transparent or white.")
        eligible_white = (alpha > 0) & np.all(rgb >= 245, axis=2) & np.any(rgb != 255, axis=2)
        if np.any(selected_white & ~eligible_white):
            raise ValueError("Off-white mask may select only visible off-white RGB245..255 pixels.")
    if np.any(selected_white & selected_alpha):
        raise ValueError("Alpha and off-white cleanup masks must not overlap.")

    corrected = rgba.copy()
    corrected[:, :, 3][selected_alpha] = 0
    if off_white_action == "transparent":
        corrected[:, :, 3][selected_white] = 0
    elif off_white_action == "white":
        corrected[:, :, :3][selected_white] = 255
    binary_selection = np.zeros_like(alpha, dtype=bool)
    if profile == "binary-alpha":
        binary_selection = (corrected[:, :, 3] > 0) & (corrected[:, :, 3] < 255)
        corrected[:, :, 3] = np.where(corrected[:, :, 3] >= 128, 255, 0).astype(np.uint8)
    changed = np.any(corrected != rgba, axis=2)
    if np.any(changed & ~(selected_alpha | selected_white | binary_selection)):
        raise ValueError("Unexpected pixel changes outside selected cleanup masks.")

    output.mkdir(parents=True, exist_ok=False)
    before = analyze(source, output / "before")
    if before["source"]["sha256"] != before_hash:
        raise ValueError("Source changed during cleanup; discard partial outputs.")
    cleaned_path = output / "cleaned.png"
    save_options = {k: info[k] for k in ("icc_profile", "dpi", "exif") if k in info}
    pnginfo = PngImagePlugin.PngInfo()
    if "srgb" in info:
        pnginfo.add(b"sRGB", bytes([info["srgb"]]))
    if "gamma" in info:
        pnginfo.add(b"gAMA", struct.pack(">I", round(info["gamma"] * 100000)))
    if "chromaticity" in info:
        pnginfo.add(b"cHRM", struct.pack(">8I", *(round(v * 100000) for v in info["chromaticity"])))
    Image.fromarray(corrected).save(cleaned_path, pnginfo=pnginfo, **save_options)
    with Image.open(cleaned_path) as saved:
        if not np.array_equal(np.array(saved.convert("RGBA")), corrected):
            raise ValueError("Saved pixel verification failed; cleanup incomplete.")
    Image.fromarray(changed.astype(np.uint8) * 255).save(output / "changed_pixels.png")
    after = analyze(cleaned_path, output / "after")
    if profile == "binary-alpha" and after["alpha"]["semi_transparent"]["pixels"] != 0:
        raise ValueError("Binary-alpha verification failed: partial alpha remains; cleanup incomplete.")
    if file_hash(source) != before_hash:
        raise ValueError("Source changed during cleanup; discard partial outputs.")
    result = {
        "cleanup_complete": True,
        "original": {"filename": source.name, "sha256": before_hash, "unchanged": True},
        "cleaned_file": "cleaned.png", "cleaned_sha256": file_hash(cleaned_path),
        "profile": profile,
        "binary_alpha_threshold": 128 if profile == "binary-alpha" else None,
        "binary_alpha_changed": sample_stats(binary_selection, total),
        "alpha_to_zero": sample_stats((alpha > 0) & (corrected[:, :, 3] == 0), total),
        "alpha_to_255": sample_stats((alpha < 255) & (corrected[:, :, 3] == 255), total),
        "alpha_removed": sample_stats(selected_alpha, total),
        "off_white_changed": sample_stats(selected_white, total),
        "off_white_action": off_white_action,
        "all_changed": sample_stats(changed, total),
        "unchanged_outside_masks": True,
        "preserve_alpha_effects": bool(preserve_alpha_effects),
        "alpha_selection": "explicit mask" if alpha_mask else "conservative alpha1..10 outside2px",
        "before_report": "before/report.json", "after_report": "after/report.json",
        "remaining_low_alpha_outside": after["alpha"]["low_alpha_outside_core_neighborhood"]["pixels"],
        "remaining_visible_off_white": after["off_white"]["visible_near_white"]["pixels"],
        "remaining_semi_transparent": after["alpha"]["semi_transparent"]["pixels"],
        "binary_alpha_compatibility": after["alpha"]["binary_alpha_compatibility"],
        "limitations": ["Geometry alone cannot infer intended transparency; inspect before and after.",
                        "Pale RGB colors remain unchanged unless explicitly masked; preserve-edges keeps alpha253, while binary-alpha intentionally normalizes partial alpha.",
                        "Remaining candidates must be reported honestly; no forced PASS.",
                        "Binary-alpha removes intended partial transparency and edge smoothing; use only for a suitable explicitly targeted copy.",
                        "Compatible RGB ICC, DPI, EXIF, sRGB, gamma and chromaticity preserved when present; other metadata may be omitted."]}
    (output / "cleanup.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--alpha-mask", type=Path)
    parser.add_argument("--off-white-mask", type=Path)
    parser.add_argument("--off-white-action", choices=("transparent", "white"))
    parser.add_argument("--preserve-alpha-effects", action="store_true")
    parser.add_argument("--profile", choices=("preserve-edges", "binary-alpha"), default="preserve-edges")
    args = parser.parse_args()
    try:
        result = clean(args.input, args.output, alpha_mask=args.alpha_mask,
                       off_white_mask=args.off_white_mask, off_white_action=args.off_white_action,
                       preserve_alpha_effects=args.preserve_alpha_effects, profile=args.profile)
    except (ValueError, OSError, Image.DecompressionBombError) as exc:
        parser.exit(2, f"Cleanup incomplete: {exc}\n")
    print(json.dumps({"cleanup_complete": True,
                      "cleaned_file": str(args.output.resolve() / "cleaned.png"),
                      "changed_pixels": result["all_changed"]["pixels"],
                      "remaining_candidates": result["remaining_low_alpha_outside"],
                      "remaining_semi_transparent": result["remaining_semi_transparent"],
                      "profile": args.profile}))


if __name__ == "__main__":
    main()


