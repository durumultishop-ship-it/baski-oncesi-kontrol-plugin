# Proportional print sizing and honest resolution checks

Apply to new production, requested size conversions and cleaned delivery copies. An explicit analysis-only request does not authorize metadata edits or resampling. Preserve the accepted character, wording, layout and original file. Size conversion is a deterministic export task; it does not call for generating a replacement character or artwork.

## Choose dimensions from the brief

Default export density is 300 DPI/PPI unless the user or actual production specification states otherwise. When no size is provided, this user's delivery preference is a minimum 5700-pixel long edge while preserving proportions. Explicit dimensions, analysis-only mode and explicit no-resize requests take priority; already larger sources are retained rather than reduced.

| Available brief | Action |
| --- | --- |
| Both physical dimensions or a named print area | Convert to pixels at 300 DPI. Treat a print area as the containing canvas, not permission to distort artwork. |
| One physical dimension | Compute the other from the accepted artwork ratio; do not invent a second side. |
| Exact pixel canvas | Use that canvas, preserve the artwork ratio with proportional contain, and center transparent padding unless the brief specifies placement. Save 300 DPI metadata. |
| No size | Use scale=max(1,5700/max(source_width,source_height)), round both scaled dimensions once, and save the copy at 300 DPI. Preserve the accepted canvas ratio, including intentional margins. Keep already larger sources unchanged in pixel size. Do not force 4500×5700 or any standard inch ratio. Report original dimensions, scale, resulting dimensions and physical size; enlargement does not establish native detail. |
| Explicit no-resize / metadata-only | Retain pixel dimensions; change DPI only if requested. No-resize alone still permits requested/default cleanup on a copy. Metadata-only permits only the requested metadata edit and skips pixel cleanup. Analysis-only retains source metadata as well as pixels. |

An explicit maximum print area does not always mean the artwork must occupy every edge. Honor requested margins and placement. By default, use the full accepted source canvas ratio, including its intentional transparent margins; do not silently trim to the visible bounding box. Fit the visible artwork separately only when the brief requests that placement or trimming. The visible bounding box used to assess native detail below does not authorize cropping. If the task requires a particular physical print size but it is missing, ask for that size while continuing independent QC. For analysis alone, calculate sizing without changing source metadata.

Formulas, rounding once at final pixel allocation:

- pixels = round(inches × DPI)
- pixels = round(centimeters /2.54 × DPI)
- inches = pixels / DPI
- centimeters = pixels / DPI ×2.54
- Contain scale = min(canvas_width / source_width, canvas_height / source_height).
- Resize both dimensions by this one scale; allow only whole-pixel rounding. Split any leftover transparent padding between opposite sides. Do not stretch, crop or rearrange the design to fill a mismatched ratio unless explicitly requested.

At 300 DPI: 14×14 inch is 4200×4200 px; 14×16 inch is 4200×4800 px; 4500×5700 px is 15×19 inch. These are examples, not defaults. A square, landscape, portrait or long banner keeps its own ratio.

No-size examples: 1000×1000 →5700×5700; 2000×1000 →5700×2850; 1122×1402 →4562×5700; 1800×6000 remains1800×6000. The 5700 threshold is a delivery-size preference, not a sharpness standard or a requirement to print at19 inches. If a retained large source exceeds the analyzer's resource limit, report that limitation rather than silently shrinking the original or claiming a completed check.

## Assess detail before enlargement

Use the highest-detail accessible source of the SAME accepted design. A larger unrelated version, altered character or previously upsampled derivative is not automatically a better source. Prefer the actual original or suitable vector source over repeated enlargement. Do not resample an already large file down and then up solely to meet a default.

Adequate pixel count alone does not establish native detail. If source provenance is unknown, record that uncertainty rather than certifying high quality from dimensions alone.

Keep three different statements separate:

1. Output pixel dimensions and DPI metadata are measurable file properties.
2. Native source detail at the intended print size is a quality constraint.
3. Enlarged pixels or higher DPI metadata do not prove newly captured detail or sharpness.

Compute native effective PPI against the occupied print area, excluding added blank padding: source artwork width in pixels divided by occupied width in inches, and similarly for height. For transparent sources, compare the visible artwork bounding box to its transformed occupied bounding box; do not count blank source pixels as detail. With no requested physical size, state that any effective-source-PPI calculation refers to printing the full export at its nominal 300 DPI size; the actual print size remains unknown and may be smaller. A source below the 300 PPI working target at that stated size merits a separate resolution WARNING, not an automatic assertion that printing will fail. This is a working target, not a universal UV/DTF/DTG standard.

When enlargement is explicitly requested or required by the no-size delivery default, proceed proportionally using a suitable high-quality resampler and disclose the source dimensions, method and factor. Do not rename interpolation as native detail. A specialized upscaler can be considered only when available and authorized, without inventing access or uploading the design through a QC-only workflow. Inspect for changed lettering, face, outlines and texture; do not let an enhancement change the approved design. If high quality cannot be established from the available source, say so plainly and identify whether a better source or smaller print size would help; a 300 DPI tag is not the fix. Still deliver the requested/default larger copy when technically possible, with the source-detail limitation accurately stated.

For new artwork, aim for a native source appropriate to the intended physical size using available tools. If tools cannot produce the requested native detail, deliver the verified result with the limitation; do not claim a high-resolution native generation or silently substitute a redesigned image.

## Export and verify the actual delivered file

1. Keep the original unchanged. Resize once from the selected source, preserve ratio and use transparent padding when required. For RGBA interpolation, use an alpha-aware/premultiplied operation to avoid light fringes. Retain appropriate color metadata without silently changing colors.
2. Save 300 DPI metadata in the resized production intermediate. PNG uses integer pixels-per-meter: values near 299.9994 PPI represent normal rounding of 300, not a meaningful failure. Read metadata back; a filename containing 300DPI proves nothing.
3. Resampling may introduce intermediate alpha. Apply the relevant cleanup profile AFTER the last resize. For Podbul flat artwork use `scripts/clean_png.py resized.png --output new-final-qc --profile binary-alpha`; it preserves the resized RGB and compatible DPI metadata. Preserve intentional soft transparency with the appropriate profile instead of blindly flattening it. If the brief requires both an intentional soft/translucent effect and zero partial alpha, explain the conflict and resolve the intended tradeoff before claiming both conditions were met; continue independent QC in the meantime.
4. Read `cleanup.json`, `before/report.json`, and `after/report.json`; inspect the source, final file, change mask, three diagnostics and close details on light/dark backgrounds. In the zero-semi-transparent profile, require saved final `alpha.semi_transparent.pixels == 0` and `alpha.binary_alpha_compatibility == "PASS"`, separately from detached residues.
5. Verify the actual final PNG's width/height, aspect-preserving placement, source hash, DPI metadata, alpha min/max and all partial-alpha counts. Never reuse a pre-resize report. Make no further pixel/metadata transformations after final QC; a byte-identical renamed copy is valid when hashes match. Recheck after any later processing.

Report off-white status, residue status, total semi-transparency/binary criterion and resolution/source-detail status separately. For example, a small source enlarged to the correct 4500×5700 output can pass output-size, metadata, alpha and off-white checks while remaining resolution WARNING at a 15×19 inch print size. Do not combine these into an unsupported overall “always high quality” promise. Keep the original preservation, three diagnostic images and final deliverable requirements from the main skill.

