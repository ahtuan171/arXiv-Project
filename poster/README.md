# A2 poster visualizations

Synchronized with main `509530151ed6339ade7c99d42c80aea28a9c8db8`.
See [review report](review/REPORT.md), [Canva replacement instructions](review/CANVA_UPDATE.md),
[final numbers](inputs/m3/poster_numbers.md) and [Q&A](inputs/m3/poster_qa_guide.md).

Start with the [compact contact sheet](figures/contact_sheet_compact.png).
The [complete sheet](figures/contact_sheet_all.png) contains 24 current figure pairs:
7 priority, 1 line alternative, 3 architecture/context, and 13 detailed supplementary figures.
Previous figures remain in Git at `be5e0e8`; the supplementary directory now contains current results.

Use the M3 priority figures 03–07 as the main story; keep M1/M2 figures 01–02 and 14–15 as concise context.
All individual SVG/PNG assets are transparent, grayscale, with PNGs at 450 DPI.
Set Canva background to ivory `#F5F3EC`. Compact assets are 142.24 mm wide with titles 17 pt,
labels 11–13 pt and notes at least 10 pt. Keep that width or enlarge proportionally.
Detailed supplementary assets use smaller type and should not be shrunk into the A2 composition.
SVG text is outlined. Preserve aspect ratio.

```sh
python -m venv /tmp/arxiv-poster-env
/tmp/arxiv-poster-env/bin/pip install -r poster/requirements.txt
/tmp/arxiv-poster-env/bin/python poster/generate_supplementary.py
/tmp/arxiv-poster-env/bin/python poster/generate.py
/tmp/arxiv-poster-env/bin/python poster/verify.py
```

Run both generators in this order to refresh contact sheets and input manifests.
`--output` supports previews; generate the supplement into `<output>/supplementary` first.
No crawling, parsing, labeling, vectorization, model fitting or notebook execution occurs.
`review/provenance.json` maps each frozen numeric snapshot to the exact main blob and SHA-256.
Architecture contracts retain verified production source commits; M3 production modules are absent
from main, so its diagram describes the recorded production revision rather than the 14-feature supplement.
Validation verifies historical figures from Git rather than requiring obsolete copies in the output tree.
