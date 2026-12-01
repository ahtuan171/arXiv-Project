# A2 poster figures

Work prepared on `feat/poster-visualizations`, based on local commit `daec0ed`, then published on `feat/poster-visualizations-review` at the user’s request. No PR write or merge. The Jupyter Book, source notebooks, and pipeline are unchanged. Existing unrelated working-tree changes were preserved.

Open [the contact sheet](figures/contact_sheet.png) to review all 13 redesigned figures. Seven priority figures are in `figures/priority/`; six supplementary figures are in `figures/optional/`. Each has a vector SVG and a transparent 450-DPI PNG. The paper-colored contact sheet is a review artifact, not a transparent poster asset.

Figures are 5.3 inches (134.62 mm) wide, intended for two columns on a portrait A2 sheet (420 × 594 mm), leaving room for margins and a gutter. Preserve the aspect ratio and place at approximately 135 mm wide or larger; shrinking to a three-column layout makes the notes too small. Titles use DejaVu Serif; labels use DejaVu Sans. SVG text is outlined to preserve typography when imported into Canva. Individual figures have transparent backgrounds: set the Canva page to `#F5F3EC`. Ink and fills use only the specified palette. Raster antialiasing adds blended edge tones.

The designs use dot plots, hatched completeness bars, numerical result tables, and thin editorial rules. Exact near-ceiling comparisons use numerical tables to avoid misleading truncated bar lengths. Complete source precision remains in the input snapshots. The optional importance figure uses a clearly labeled symmetric log axis to retain both signs and the wide dynamic range.

Reproduce from the repository root:

```sh
python -m venv /tmp/arxiv-poster-env
/tmp/arxiv-poster-env/bin/pip install -r poster/requirements.txt
/tmp/arxiv-poster-env/bin/python poster/generate.py
# Optional: 300–600 DPI; isolated output directory
/tmp/arxiv-poster-env/bin/python poster/generate.py --dpi 600 --output /tmp/poster-600
```

The generator works from any current directory. It uses the noninteractive Agg backend and reads only the frozen JSON/CSV inputs. It validates count sums, cross-export equality, metric denominator identities, rank reconstruction, and M2 reduction/completeness calculations before rendering. It also checks text stays within the physical canvas, PNG transparency, and embedded raster DPI. No crawl, parse, label, model fit, or notebook execution occurs.

[The review report](review/REPORT.md) records sources, limitations, and statistical findings. [The manifest](figures/manifest.json) lists the source fields, aggregation, derivations, dimensions, and input SHA-256 hashes for each output. All numerical sources are in `inputs/`, deliberately outside the repository's ignored `data/` directories.

Added files:

- `generate.py`, `newspaper.mplstyle`, `requirements.txt`, this README.
- `inputs/m2/`: five unmodified M2 JSON/CSV exports copied from PR #16's exact head.
- `inputs/m3/`: seven CSV files, `m3_summary.json`, and the two original Markdown notes copied from `m3_poster.zip` without changing their bytes.
- `review/pr16.json`, `review/provenance.json`, `review/REPORT.md`.
- `figures/priority/`: 7 SVG/PNG pairs; `figures/optional/`: 6 SVG/PNG pairs.
- `figures/contact_sheet.png`, `figures/manifest.json`.

The supplied ZIP and pre-existing local files were not modified. Input notes retain their original wording; the review report explains claims that cannot be established from the summaries.
