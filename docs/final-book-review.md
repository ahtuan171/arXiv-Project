# Final Jupyter Book review

Base main: `509530151ed6339ade7c99d42c80aea28a9c8db8`.
Branch: `feat/final-book-storytelling`, created from fetched main in an isolated worktree.
Poster branch remains at `6d0cc8382425335081f6c3a7c1c536f345b56578`; PR #18 is closed,
unmerged (`mergedAt=null`) as inspected. Neither it nor production M3 was merged.
No Canva, raw data, labels, EDA evidence, production algorithms or experimental results changed.

## A. Changes

M1 keeps its corpus/coverage/benchmark analyses, adds a denominator-aware KPI overview
and implemented crawling workflow, corrects 11 to 36 aggregate batches and the
observed maximum version count (15), distinguishes reference status success (99.77%)
from nonempty successful records (75.6%), and qualifies unsupported causal claims.
Source metadata describes the Colab testbed as team-reported, not independently verified.
Source-file decimal units and binary tracker MiB/GiB conversions are distinguished.

M2 keeps schemas, interactive analysis, deduplication and the failure appendix. Adds
an actual node-kind hierarchy, a clearly constructed Before–After example, source KPIs,
exact same-citation-key merging semantics, findings and a transition to M3.
Tables are kind=figure in the inspected parser; the diagram does not invent a table kind.

M3 becomes ten sections: problem; architecture; labels/split; candidates/features;
feature AUC; model choice; evaluation; ablation; errors/runtime; findings/limits.
Explains all 16 production features and the 14-feature supplement, including the
query-constant context variables, gated sequence feature, bidirectional containment,
missing-year sentinel and limited context-parent lookup. No production importance
chart is added: univariate AUC is kept separate from model importance.
No observed matching cases are fabricated from unavailable query-level evidence.

Global changes: homepage overview, short TOC labels, Vietnamese UI, numbered captions,
shared blue/orange/green/gray family, stacked static panels for web readability,
code toggles, scroll-contained wide tables/plots and wrapped long endpoints.
Workflow diagrams use responsive, selectable HTML text; wide analytical figures
include an explicit horizontal-scroll hint on mobile.
One installed Plotly bundle is written to ignored build output and shared by charts,
rather than repeated CDN scripts. Duplicate inline scripts from overlapping extensions
are deduplicated without collapsing distinct script bodies. Standard MathJax browser
rendering still uses its CDN; this does not require networking during compilation.

## B. Before and after

Counts below are whitespace-delimited Markdown words (Vietnamese syllables separated
by spaces count separately), rendered figure blocks and tables. Multiple panels may
share one figure block; before counts follow the original code's display calls and
existing Markdown tables, after counts are checked in executed HTML.

| Chapter | Markdown before → after | Figure blocks before → after | Tables before → after |
|---|---:|---:|---:|
| 01_m1_crawling | 2721 → 2840 | 7 → 8 | 5 → 6 |
| 02_m2_parsing | 2413 → 2913 | 6 → 7 | 10 → 11 |
| 03_m3_matching | 822 → 2105 | 1 → 8 | 7 → 6 |

All useful original M1/M2 analytical sections and charts remain; original Markdown
character retention is recorded in validation.json. Notebook cached outputs were
cleared so new builds establish their own execution evidence.

## C. Visualization inventory

| Location | Purpose | Canonical source / implementation |
|---|---|---|
| Homepage 0.1 | M1 → M2 → M3 dependency overview | Repository table/pipeline contracts |
| M1 1.0 | Discovery, versions, download, extraction, references, manifest/resume | src/milestone1_pipeline.ipynb and metadata/download/reference modules |
| M1 existing 1.1–1.8 | Preserve status, distributions, coverage, benchmarks; use vertical panels | book/_data/m1_summary.json |
| M2 2.0 | Actual hierarchical node kinds and per-version output roles | src/parser_module/hierarchy_builder.py; src/deduplicator.py |
| M2 existing 2.1–2.6 | Preserve parsing/BibTeX/dedup/runtime analyses, embed Plotly offline | book/_data/m2_summary.json and existing CSVs |
| M3 3.1 | Production matching flow and supplement boundary | Production revision 46fbf46, separate from main |
| M3 3.2 | Split GT counts and manual-source/automatic entry counts | metrics_by_partition.csv; metrics_manual_vs_auto.csv |
| M3 3.3 | All 14 individual feature AUCs, explicit chance/detail scale | feature_auc.csv |
| M3 3.4 | Member-mean ranking performance versus classifier fit cost | model_benchmark_5members_mean.csv |
| M3 3.5 | Pooled all-entry versus positive-only denominators | metrics_by_partition.csv:test |
| M3 3.6 | Source-specific/pooled ablation and full-precision score drops | ablation_study.csv; 116/120 positive source weights |
| M3 3.7 | Overlapping descriptive strata, raw cases/n and rates | error_factors.csv; error_analysis.rows |
| M3 3.8 | Five-run summed stages including unattributed wall time | m3_summary.json:system_benchmark_summary |

M3 sources are under `docs/review-evidence/m3/five-member-run/`. Figures and tables
are created during book execution; no poster directory, static figure exports, contact
sheets, duplicated datasets or large binary files are introduced on this branch.

## D. Data consistency and poster comparison

Canonical data blobs match main byte-for-byte; existing poster M2/M3 numeric snapshots
were compared byte-for-byte to those same sources. Hashes are recorded in validation.json.
Poster numbers, Q&A and Canva corrections at `6d0cc83` were reviewed for matching claims.

- M1: 24,999/25,000 publications; 41,551 discovered versions; publication TeX 90.64%
  versus version content 98.21%. Missing ID and failed statuses remain disclosed.
- M2: 24,721 processed, 99.91% parser completion on 22,658 TeX publications,
  14,267,937 deduplicated elements; reductions 35.20% content / 41.42% bibliography.
  Audited Parquet 1,276,940 versus pre-export 1,277,115; net 175 across 14 papers,
  with two-way discrepancies and unresolved upstream cause, not proven empty-key filtering.
- M3: 3,095 publications / 164,930 entries; manual-source 25/1,058 and automatic
  3,070/163,872. Quotas reconcile to each of the five members.
- Model means: learned all-entry MRR@5 0.50156; positive-only 1.00000. Fit times
  LR 4.35176 s / RF 175.85816 s / LightGBM 17.47708 s, distinct from total system training.
- Pooled test: 10 publications, 472 entries, 236 with GT and 236 without;
  MRR@5 0.5000 all-entry versus 1.0000 positive-only. Missing GT is not a verified negative
  or a correct abstention. The 0.50156 member mean has a different weighting.
- AUC uses all 14 final source values, including exact ID 0.7027176379095488,
  word TF-IDF 0.940719939874591 and char TF-IDF 0.9302027331757963.
- Converged supplemental pooled MRR: 1.0000 / 0.9866 / 0.9894 / 0.9668;
  drops are calculated from full-precision CSV values, source-weighted 116/120.
  Training-only TF-IDF is distinguished from within-publication production TF-IDF.
- Coverage is 236 supplemental positive test queries only; zero absent pair/GT candidates
  in supplied inputs. This does not establish coverage of all no-GT entries or arXiv.
- Runtime: 2741.7544 s across five independent runs, 243.3913 s unattributed;
  feature engineering 1390.1848 s (~50.7%). RAM/storage retain their recorded measurement scope.

## E. Executed validation

`python -m unittest discover -s book/tests -v`: **25 passed** (14 existing + 11 new).
New regressions reject wrong denominators, pooled/member-mean substitutions, quota
mismatches, stale ablation values, missing unattributed time, wrong coverage scope,
corrupt error rates, incomplete AUCs and duplicate inline asset declarations.
All notebook code compiles and remains toggle-collapsed.
The first lightweight Actions run exposed a new test importing unavailable Plotly/Sphinx.
Asset loading is now lazy and its fixture has no Sphinx dependency; all 25 tests also
pass in a fresh root-requirements-only environment where both packages are absent.
See lightweight-tests.txt. The full book environment still passes its clean offline build.

A **clean** `jupyter-book build book --all --warningiserror` passed with external
Python socket connections blocked and localhost permitted for Jupyter kernels.
All three notebooks executed afresh; all three HTML pages and intro were generated.
No raw Parquet, external APIs, production module imports or model training were needed.
Original unrelated recovery-suite failures recorded in PR16/17 were not hidden or rerun
as part of these report checks; this is not a claim that every repository test passes.

Chromium reviewed intro and all three chapters at 1440 px and 390 px. No page-width
overflow, missing image, failed request, JavaScript error or math error remained.
All three Plotly charts render and the code toggles open/close on each chapter.
Wide charts/tables scroll within their frames on mobile; they are not scaled to illegible widths.
All chapter full-page screenshots and individual static figure screenshots are retained
outside Git in `/home/victor/Documents/NMKHDL/review-artifacts/final-book-storytelling/`.
The actual chapter screenshots and M3 figure panels were visually inspected, with legends
moved clear of annotations and data. See browser.json and links.json for check scope.

The four-page link scan checked 290 local file/fragment targets with **0 broken**;
all **9 external URLs returned HTTP 200** after retrying one transient GitHub 503;
the unsuccessful attempt is retained in links.json. External fragment correctness is not
inferred solely from HTTP success. The report source/document diff has no whitespace errors.
GitHub Actions status for the final head is reported in the PR; no production Pages
update is claimed before main merge and successful deployment.

## F. Remaining limitations

Research: independent human curation remains unresolved (integrity blocked; supplement
completed_provisional); small test publication count; labeling-rule overlap; sampled-pair
AUC and training-inclusive observational error strata. All 14 non-rank-1 positives
occur in training. Predictions-table checks are not full Hugging Face schema validation.
M2's bibliography discrepancy and historical benchmark measurement limits remain.
The 16-feature production implementation lives on a recorded separate branch.

Submission: no verified public HF dataset URL is available in this evidence; no link is
invented. The [official statement](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/)
also specifies a separate report repository, while this book is currently in the code
repository. Resolving submission logistics, dataset hosting and missing review evidence
requires owner work beyond presentation; this change does not certify full submission compliance.

## G. Review readiness

Reporting work is ready for human review, subject to the actual final-head Actions results.
Merge recommendation is for the scoped reporting improvements with the disclosed limitations,
not certification of the unresolved dataset/curation/submission requirements. Do not merge
automatically. Branch and commit/PR URL are recorded in the PR description.

Changed files are confined to the three book notebooks, report helpers/style/extension,
book config/TOC/intro, targeted report tests, README and these review documents/evidence.
The existing poster branch, all canonical numeric inputs, EDA notebooks and src are unchanged.
