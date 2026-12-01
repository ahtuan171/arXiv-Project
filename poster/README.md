# A2 poster visualizations

Revised on `feat/poster-visualizations-review`; no merge into `main`. Research pipelines and the Jupyter Book are untouched.

Review the [compact contact sheet](figures/contact_sheet_compact.png), [new figures including the line alternative](figures/contact_sheet.png), or [all 24 new and supplementary figures](figures/contact_sheet_all.png). The [redesign review](review/REPORT.md) explains each change, data scope, implementation evidence, and validation. The previous [statistical audit](review/INITIAL_REVIEW.md) is retained.

## Files and print use

| Directory | Contents |
|---|---|
| `figures/priority/` | Seven redesigned poster figures, 01–07 |
| `figures/alternatives/` | Figure 01b, the line-chart alternative |
| `figures/additional/` | Corpus funnel (14), M2 hierarchy/deduplication (15), M3 matching architecture (16) |
| `figures/supplementary/priority/` | Original seven full-detail figures, unchanged |
| `figures/supplementary/optional/` | Original six supplementary analysis figures, unchanged |
| `inputs/m2/`, `inputs/m3/` | Original frozen statistics and notes, unchanged |
| `inputs/architecture.json` | Implementation contracts with exact Git commits, paths, function line ranges, and source hashes |

Every figure has a transparent SVG and PNG. Revised PNGs are **450 DPI** by default. At their native width of **5.6 inches / 142.24 mm**, titles are 17 pt, most labels are 11–13 pt, and short captions/schema text are at least 10 pt. This is larger than the previous 6.7–10 pt detail text. Use approximately 142 mm or greater in Canva; at 170 mm, a 10 pt note prints as approximately 12 pt. Maintain aspect ratio. Figures 15–16 are taller diagrams; select the panels needed for the poster rather than fitting every supplemental panel on the A2 sheet.

Set the Canva paper to `#F5F3EC`. The assets retain transparency; only contact sheets are composited on the paper color. SVG text is outlined for consistent typography. The palette remains `#171717`, `#555555`, `#999999`, `#D8D4CA`, `#F5F3EC`. No saturated colors, gradients, or decorative imagery are used.

## Reproduce and verify

From the repository root:

```sh
python -m venv /tmp/arxiv-poster-env
/tmp/arxiv-poster-env/bin/pip install -r poster/requirements.txt
/tmp/arxiv-poster-env/bin/python poster/generate.py
/tmp/arxiv-poster-env/bin/python poster/verify.py
```

The noninteractive generator works from any current directory. Optional `--dpi 300..600` and `--output /tmp/poster-preview` render the new figures to another directory. `verify.py --output /tmp/poster-preview` checks those outputs while still checking original assets in their archived location. The all-figures contact sheet is made when the output directory contains the supplementary archive; it is generated for the default location.

`generate.py` consumes frozen summaries and implementation contracts. `rendering.py` provides typography, flow nodes, connectors, layout checks, SVG/PNG exports, and contact sheets. `verify.py` independently checks source values, input/archive hashes, and output formats. `figures/manifest.json` records full-precision plotted values, source fields, evaluation scope, physical dimensions, and source hashes; `figures/validation.json` records per-figure font sizes and layout results.

`generate_supplementary.py` and `supplementary.mplstyle` retain the original full-detail rendering workflow. Its default output is `figures/supplementary/`; ordinary generation does not overwrite the archive. Explicitly regenerating those originals changes export metadata and may invalidate their preservation hashes, so use an alternate `--output` for experimentation.

No crawling, parsing, labeling, vectorization, model fitting, or notebook execution is performed. The implementation diagrams describe existing code; they do not execute it. Missing original histogram data and unresolved statistical provenance limits are documented in the review reports.
