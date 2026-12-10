# Selective cleanup and final verification

Use this procedure for POD production and supplied PNGs, unless the user asks for analysis only. The user has requested cleanup as part of this workflow. Preserve the original and make a separately named final copy. Do not silently erase intentional artwork just to reduce a detector count.

## Review before changing pixels

1. Run `scripts/analyze_png.py` on the actual source into a new review directory. Inspect its three images plus the source and region CSV. Identify intended effects: pale ingredients, highlights, cream lettering, textures, antialiasing, soft shadows and glows are not automatically errors.
2. For ordinary solid artwork with unintended faint exterior residue and no intended soft transparency, the conservative default below is appropriate. For intentional or uncertain transparency, add `--preserve-alpha-effects`; use an explicit reviewed alpha mask only for confirmed unwanted regions. Masks can be constructed deterministically from the measured data and region selections; do not generate or estimate the mask from a screenshot.
3. Keep the decoded RGB values, normal edge smoothing and intended pale shades unchanged unless a reviewed mask specifically selects an accidental off-white area.

## Conservative cleanup

This is the `preserve-edges` profile. It protects normal alpha antialiasing and intentional near-opaque ink; it cannot satisfy a requirement of zero semi-transparent pixels. For this user's flat Podbul artwork, use the separate binary-alpha delivery profile below after checking that no intentional soft transparency is required.

```text
python "<skill-directory>/scripts/clean_png.py" "<actual-source.png>" --output "<new-cleanup-directory>"
```

The script writes a new `cleaned.png` and never overwrites the original. It removes only alpha1–10 pixels more than two pixels away, in a square neighborhood, from any alpha>=51 pixel. No general opacity boosting, RGB repainting, resizing, palette normalization or deletion of every semi-transparent edge is performed. Near-core alpha is preserved. If there is no reference core, default removal fails explicitly rather than erasing a translucent design. These thresholds are cleanup heuristics, not universal print standards.

## Binary-alpha delivery for Podbul flat artwork

```text
python "<skill-directory>/scripts/clean_png.py" "<actual-source.png>" --output "<new-podbul-directory>" --profile binary-alpha
```

This explicitly normalizes alpha<128 to0 and alpha>=128 to255, including nearly opaque alpha252–254. It leaves RGB unchanged unless a separate reviewed off-white correction was requested. Original bytes are preserved. Source files whose visible content would all be erased by the threshold fail explicitly. Do not combine this profile with `--preserve-alpha-effects` or `--alpha-mask`; those options contradict global binary-alpha normalization and are rejected.

After saving, require `after/report.json` -> `alpha.semi_transparent.pixels == 0`, and `alpha.binary_alpha_compatibility == "PASS"`. Keep total partial-alpha counts separate from `low_alpha_outside_core_neighborhood`: zero detached residues does not mean zero semi-transparency. PASS for the binary criterion is not a guarantee of other platform criteria or a claim that the actual Podbul interface was tested.

This profile intentionally removes partial alpha at normal edges and can create harder or jagged boundaries or lose thin details. Inspect a close view of lettering, fine details and outlines against both light and dark backgrounds. For intentionally translucent graphics, preserve those effects using `preserve-edges`, explain the conflict with zero semi-transparency and do not silently flatten them. Re-exporting or resampling later may create new partial alpha; inspect the actual file after that transformation.

For a design with intentional or uncertain alpha effects:

```text
python "<skill-directory>/scripts/clean_png.py" "<actual-source.png>" --output "<new-cleanup-directory>" --preserve-alpha-effects
```

This disables default alpha removal. To remove only reviewed residues, add `--alpha-mask "<mask.png>"`. When supplied, the alpha mask replaces the default selection: it does not add blanket cleanup elsewhere. Selected pixels must have alpha1–50 and be outside the2px core neighborhood; selecting other pixels fails. The script does not identify artistic intent on its own.

## Confirmed accidental off-white

There is **no automatic global replacement** of near-white colors. Leave cream, flour, highlights and pastels intact. If a region has been identified as an unintended background residue or an accidental tint of an area meant to be exact white, create an explicit `--off-white-mask` and select the intended action:

```text
python "<skill-directory>/scripts/clean_png.py" "<actual-source.png>" --output "<new-cleanup-directory>" --off-white-mask "<mask.png>" --off-white-action transparent
```

Use `--off-white-action white` instead only when that selected region is meant to print pure RGB255,255,255. It preserves alpha. `transparent` sets only alpha to0, leaving the hidden RGB samples unchanged. Selected pixels must have alpha>0 and all RGB channels245–255, excluding pure white. Never select an intended pale ingredient to clear the warning.

## Mask contract

- Original-size, single-frame grayscale PNG (`L` or `1`); only values0 and255.
-255 means the pixel is explicitly selected;0 means preserve it.
- Exact source dimensions; no resize, JPEG or screenshot-derived masks.
- Alpha and off-white selections cannot overlap. Ineligible selections fail before writing an output directory.
- The assistant reviews the selection in the design context. This is not a request for repeated user approval when cleanup has already been requested.

## Required after cleanup

- Read `cleanup.json`, `before/report.json`, `after/report.json` and `changed_pixels.png`.
- Compare the source and cleaned file visually; inspect the three images in `after/`. Verify text, layout, intended transparency and colors. Source SHA-256 must remain unchanged, and decoded pixels outside the cleanup masks must be preserved.
- Deliver `cleaned.png` as the main file, the raw source as the preserved original, the three **after** diagnostic images, and a concise before/after count of changed pixels. Report all partial-alpha pixels and the selected profile, not only detached-residue counts. Keep warnings for remaining candidates; don't force PASS.
- A zero-change run is not proof of cleanliness: explain whether no cleanup was needed, effects were preserved, or evidence was insufficient. If a cleanup damages an intended effect, discard that derivative and narrow the selection from the source.
- At most two cleanup passes. Run the analyzer again on the final file and report unresolved risk rather than repeatedly thresholding the artwork.
- New files are RGBA8 and retain compatible RGB ICC, DPI, EXIF, sRGB, gamma and chromaticity when present; other metadata may be omitted. Non-RGB ICC profiles are explicitly rejected for cleanup rather than reattached to an incompatible RGBA file or silently color-converted.16-bit and animated PNG remain unsupported and must not be silently converted for exact sample analysis.

If execution or actual file bytes are unavailable, clearly say cleanup was not performed. Never label an image cleaned merely because the generation prompt requested clean edges.


