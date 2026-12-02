# Final book implementation plan

Base: main `509530151ed6339ade7c99d42c80aea28a9c8db8`.
Branch: `feat/final-book-storytelling`; isolated worktree; poster branch unchanged.

## Inputs inspected

Three book chapters and corresponding EDA notebooks; M1/M2 committed summaries;
M3 schema-3 summary, partition/source/model/AUC/ablation/error/coverage exports;
PR16/17 reviews; PR18 and poster generators, rendering, figures, numbers and Q&A
at `6d0cc83`; production M3 feature/label/pipeline source at `46fbf46`;
M2 parser, cleaner, multi-file gatherer and deduplicator.
Official statement and milestone pages: https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/.
The requirements prescribe figures/tables generated during compilation; final dataset
hosting and a separate report repository remain submission considerations, not claims of compliance.

## Implementation

- `book/01_m1_crawling.ipynb`: keep analysis and figures; KPI/denominator overview,
  actual workflow diagram, correct 36 batches and reference scope, qualify causal
  explanations and add findings/transition. Preserve most existing content.
- `book/02_m2_parsing.ipynb`: keep schemas, charts and appendix; KPI overview,
  actual node hierarchy (tables are kind=figure), explicitly illustrative before/after,
  precise citation-key deduplication and M3 transition.
- `book/03_m3_matching.ipynb`: ten sections, roughly 2,000–2,500 whitespace-delimited
  Markdown tokens in Vietnamese where useful. Eight figures: architecture; source/split
  composition; all 14 AUCs; model score/cost; test denominators; ablation; overlapping
  error strata; summed runtime including unattributed time. Explain all 16 production
  features, query-constant context, actual normalization, training-only supplemental
  TF-IDF, metrics, coverage and limitations. No invented observed cases.
- `book/_reporting.py`: small common web chart/caption/diagram helpers; no production imports.
- `book/_m3_report.py`: canonical loading and numerical reconciliation only, not fitting.
- `book/intro.md`, `_config.yml`, `_static/report.css`, `README.md`: overview diagram,
  navigation, captions, responsive tables/plots, hidden-toggle code and offline assets.
- `book/tests/`: targeted regression tests for denominator/source/ablation/timing
  reconciliation and offline notebook dependencies.
- `docs/final-book-review.md`: before/after inventory, evidence mapping, validation,
  poster consistency, unresolved submission/research issues and review readiness.

## Risks and controls

Keep publication versus version and pooled versus member-mean denominators separate.
Independent human review remains unresolved; no-GT is not a verified negative.
M2 175-entry discrepancy spans 14 papers; cause unresolved. M3 production modules
are on a recorded separate revision, absent from main. Two context features cannot
by themselves order same-query candidates in additive LR. Do not generalize AUC,
error strata, benchmark hardware effects or candidate coverage beyond measured scope.
Existing Plotly uses a CDN: replace with embedded JS so compiled pages render offline.
Do not invent an HF URL. Do not change datasets, labels, EDA evidence or production code.

## Validation

Run `python -m unittest discover -s book/tests -v`; clean forced
`jupyter-book build book --all --warningiserror`; verify three executed HTML pages;
network-disabled build; local browser checks at desktop/mobile widths, screenshots,
math/Plotly/code-toggle/table/figure/link checks. Keep build output/screenshots outside
Git, attaching preview artifacts through CI where practical. Check allowed-path diff,
push one PR, await actual Actions outcomes, do not merge or claim Pages deployment.
