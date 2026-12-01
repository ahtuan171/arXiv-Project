# Source review and statistical audit

Reviewed locally on 2026-12-01 (Asia/Ho_Chi_Minh). PR #16 is open, head `6b4b0ecf6618eb2a8d94a57e53d8dc42dfad5f15`, branch `feat/02_eda_m2`, targeting `main`. Its title is “Feat/02 eda m2” and its description is empty. Read-only PR inspection and Git fetch were used; nothing was posted to GitHub. The poster branch was created from the user's current local branch, `feat/jsonl-to-parquet`, at `daec0ed`, without merging PR #16.

Inspected both PR notebooks, including calculation and plotting cells: `notebooks/02_eda_m2.ipynb` and `book/02_m2_parsing.ipynb`. Also inspected the current repository's book notebook and structure, and read the M3 notebook from existing remote-tracking branch `origin/feat/03_eda_m3` at `fc9183dbdb8dde35f1ff1c444f2fe4fbe3c65583` to establish evaluation definitions. Notebook source hashes and the ZIP hash are in `provenance.json`. No notebook was executed.

The current local book notebook is a two-cell placeholder; the populated PR version was reviewed through its exact Git blob rather than replacing that file. The PR's EDA exports summary JSON plus four CSV files; its notebook uses wide, saturated Matplotlib plots saved at 150 DPI. The book combines Plotly and Matplotlib and consumes the summaries. The new generator is isolated under `poster/`, uses snapshots from that exact PR head, and does not modify either notebook, book data, dependencies, TOC, or report behavior.

## Figure sources

All paths below are relative to `poster/inputs/`. Every figure is exported as both SVG and transparent PNG. The manifest identifies exact fields and hashes.

| Figure | Source of truth | Scope and design |
|---|---|---|
| `01_m2_dedup` | `m2/m2_dedup_by_versions.csv`; `m2/m2_summary.json:m2_metrics` | Dot comparison of removal percentages by TeX-version group; ratios of summed counts, not average per-paper ratios. Overall reductions are separately labeled. |
| `02_m2_completeness` | `m2/m2_summary.json:bibtex_parquet_audit` | Six fields; populated vs missing hatch; denominator 1,276,940 audited entries. |
| `03_m3_labeling_split` | `m3/m3_summary.json:labelling_quota_summary`; `m3/metrics_by_partition.csv` | Manual/auto entry totals and exact paper-level split counts, positives and no-GT. No proportional split chart hides the small test set. |
| `04_m3_feature_auc` | `m3/feature_auc.csv` | All 14 pairwise feature AUCs; descriptive sampled mixed-partition pool, not held-out model AUC. |
| `05_m3_models_efficiency` | `m3/model_benchmark_5members_mean.csv` | Four models; mean test MRR@5 all/positive and mean training seconds, explicitly five-member arithmetic means. |
| `06_m3_final_pooled_test` | `m3/metrics_by_partition.csv:test` | Pooled final predictions; 472 all entries, 236 positives; denominators alongside MRR@5. |
| `07_m3_ablation` | `m3/ablation_study.csv` | Four original configurations; pooled positive-only test scores for all/manual/auto; direct numeric table. |
| `optional/08_m3_partition_mrr` | `m3/metrics_by_partition.csv` | Pooled train/validation/test/ALL, all-entry and positive-only MRR. |
| `optional/09_m3_label_source_mrr` | `m3/metrics_manual_vs_auto.csv` | All six partition/provenance strata, both MRR denominators. |
| `optional/10_m3_rank_outcomes` | `m3/metrics_by_partition.csv`; cross-check `m3/error_factors.csv` | Integer rank counts reconstructed from metric identities; see derivation below. |
| `optional/11_m3_feature_importance` | `m3/feature_importance_5members.csv` | All 16 exported features; mean ± between-member SD, signed symmetric log axis. |
| `optional/12_m3_error_factors` | `m3/error_factors.csv` | All six factors, presence/absence, original rounded rates plus exact numerator/denominator; all partitions. |
| `optional/13_m3_system_efficiency` | `m3/m3_summary.json:system_benchmark_summary` | Stage times summed across five independent runs; reported wall-time difference kept unassigned. |

## Inspection of all eight original PNGs

Visually inspected all eight original figures together in a temporary contact sheet and reviewed every associated CSV/JSON statistic. Original PNGs are left intact in the supplied ZIP.

| Original PNG | Redesigned coverage |
|---|---|
| `fig1_dataset_overview.png` | Its bibliography completeness concept becomes `02_m2_completeness`, explicitly using the complete M2 audit. The M3 bibliography-size histogram cannot be regenerated from the summaries; no histogram was inferred from pixels. This is not presented as a reproduction of the M3 histogram or its exact M3 field audit. |
| `fig2_mrr_by_partition.png` | Optional figures 08 and 09; priority figure 06 isolates the final pooled test result. |
| `fig3_rank_distribution.png` | Optional figure 10 retains exact counts rather than tiny percentage bars. |
| `fig4_feature_auc.png` | Priority figure 04, all 14 features and original direction conventions. |
| `fig5_error_factors.png` | Optional figure 12, all 12 strata and explicit denominators. |
| `fig_feature_importance.png` | Optional figure 11 expands the original top-12 display to all 16 available rows. |
| `fig_model_comparison.png` | Priority figure 05 retains test scores and training time. Validation scores, recall, latency and RAM remain in the original CSV/JSON; they are not relabeled or recomputed. |
| `fig_ablation_study.png` | Priority figure 07 shows exact scores without near-ceiling grouped bars. All original Hit@1 values are retained in the input CSV. The original percent-drop panel is redundant with those scores and is not repeated. |

## Statistical findings and interpretation

1. **Pooled and member-mean MRR differ.** Final pooled test MRR@5 is exactly **0.5000** over 472 entries; positive-only is **1.0000** over 236 positives. The three learned models' **0.50156** in the benchmark CSV is an unweighted mean of five members, not that pooled score. Baseline member-mean all-entry/positive-only test scores are 0.49274 / 0.98464. These are different estimands, not contradictory results; no synthetic pooled per-model scores were created.

2. **No GT is not a verified negative.** The M3 notebook sets rank to −1 when the ground-truth ID is absent. For a valid ground-truth ID it sets rank to 0 on a top-five miss, or 1–5 when found among `cand_1`…`cand_5`. Reciprocal rank is 0 for both absent-GT and miss cases, but positive-only metrics include the miss and exclude absent GT. All-entry MRR includes absent GT as zero. Figures preserve that convention and never call the 108,685 no-GT entries verified negatives. There is no separate verified-negative count in these exports.

3. **“Auto-verified” is a provenance category.** In the inspected M3 EDA notebook, non-manual papers belonging to members with matched manual-label files receive this tag. The tag alone does not demonstrate independent entry-by-entry verification or establish negative-match truth. The quota summary reports mean auto coverage 19.62% across members; it is not the fraction of entries or papers assigned to a dataset partition. Manual/auto quotas and split counts are consistent in the supplied summaries.

4. **M2 bibliography denominators differ by 175 entries.** Deduplication statistics count **1,277,115** records, whereas the Parquet field-completeness audit counts **1,276,940**. The original QA note attributes the gap to filtering empty citation keys at export; the summaries alone do not prove that cause. The figures deliberately use the pre-export counts for deduplication and audited counts for field completeness. No discrepancy was silently corrected.

5. **M2 deduplication rates must use ratios of sums.** The CSV includes both `mean_dedup_ratio` and `el_reduction_pct`; these are not interchangeable. The plotted 4.20%, 38.54%, 52.07%, 62.27% element reductions use the latter. Overall element reduction is 35.20%; among multi-version papers it is 47.77%. The version groups count TeX versions, not every discovered version. The single-version group measures within-version duplication. Successful groups sum to 22,638 papers.

6. **Field completeness measures presence.** The PR checks nonempty strings for title/journal/URL/DOI, nonempty author arrays, and non-null years. These checks do not establish semantic accuracy. The exported audit gives title 99.73%, authors 98.66%, year 98.53%, journal 92.21%, URL 34.55%, DOI 33.29%. Likewise, parse `success` only means the parser completed, not that its extracted content was manually validated.

7. **Pairwise AUC is not held-out model performance.** The M3 notebook builds a pool containing manual papers, validation and test papers, plus up to 150 sampled auto-training papers (seed 42). It computes univariate ROC-AUC across that pool, negating `year_abs_diff`, `author_count_diff`, and `year_missing` scores. Direction and values are preserved. Pair counts, per-partition AUC and uncertainty are not exported. The displayed 0.4980 year-missing AUC is retained, not flipped above chance.

8. **Ablation “All” means all positive test entries.** It is not the all-entry 0.5000 metric. The notebook fits logistic regression on the original sampled pair training subset and evaluates positive-labeled test queries across 10 papers (5 manual, 5 auto). All/manual/auto positive denominators are 236 / 116 / 120. The weighted manual/auto scores agree with each All score. Full configuration has 14 features; removing ID leaves 13, removing ID/title-exact/title-sequence leaves 11, author/year-only leaves 5. These results do not, on their own, prove absence of shortcut learning or broad generalization from only five manually labeled test papers. The original notebook's stronger interpretation is not repeated.

9. **Importance and AUC/ablation use different feature sets.** The model-importance export contains 16 features, including citation context. AUC/ablation has 14. Importance uses mean permutation importance across members, with pandas sample SD across member means (`ddof=1`), not standard error or a confidence interval. The ID importance is 0.038795 ± 0.061082; retaining the full error bar includes negative values. Tiny signed importances are not rounded to exact zero in the input snapshots or transformed into percentage shares.

10. **Rank outcomes are recoverable without predictions.** For each partition, `n_non1 = round(n_positive × (1 − Hit@1_pos))`. This yields 14 training cases and zero validation/test cases. Hit@3 = Hit@5 = 1 means no miss and no rank >3; the total reciprocal-rank deficit of 7 equals `14 × (1 − 1/2)`, which implies all 14 are rank 2. Thus train rank 1/2–5/miss/no-GT = 55,756 / 14 / 0 / 108,169, and validation+test = 475 / 0 / 0 / 516. Every true/false factor pair in the error CSV independently totals 56,245 positives and 14 non-rank-1 cases. Reconstruction uses full-precision exports, not rounded labels read from the PNG.

11. **Error-factor analysis includes training cases.** `ERR_PARTS = "all"` in the source notebook. All 14 observed non-rank-1 outcomes belong to training, and the factor strata overlap. These rates are not test error rates or causal effects. Zero observed cases in the 465 missing-year positives does not establish immunity to that factor. No confidence interval was invented.

12. **Benchmark times describe multiple runs.** M3 wall time is the sum of five independent runs, **2,741.75 s**, not a single end-to-end elapsed time or parallel speedup. Listed stage times sum to **2,498.36 s**, leaving **243.39 s** unassigned in the summary. No named overhead stage was invented. The model benchmark's mean training times are a different aggregation. Their sum times five (988.435 s) agrees with total system training time 988.44 s to rounding. M2 also labels its benchmark as independent runs summed. JSON output bytes and compressed Parquet bytes are separate storage definitions.

## Missing inputs and limits

- The ZIP does not contain the bibliography-entries-per-paper observations, bin edges/counts, or M3 field completeness export used by `fig1_dataset_overview.png`. Its histogram and exact M3 completeness panel cannot be regenerated faithfully. The new completeness figure uses the explicit M2 audit requested as a priority figure.
- Raw M3 predictions, candidate-pair features, label files, member benchmark rows, and member importance rows are not supplied here. This workflow consumes their existing summaries; no upstream processing was rerun. It cannot independently verify labels, recompute AUC/ablation, quantify split uncertainty, infer verified-negative counts, or recreate per-paper distributions.
- Aggregate JSON/CSV counts and metric identities agree within numerical precision. Differences above are documented scope/aggregation differences or unresolved provenance limitations, not corrected results.

## Validation and files

Ran the dedicated generator at 450 DPI. All cross-export assertions passed; all 13 PNGs have transparent corners and 450-DPI metadata. All SVGs and PNGs were checked for dimensions, palette, and text bounds; the contact sheet was visually inspected. Figures use outlined SVG text to preserve font appearance. Inputs were verified byte-for-byte against the ZIP and exact PR-head blobs. No changes were made to tracked repository files outside `poster/`; the pre-existing `.env.example` deletion and untracked files remain untouched.

The complete added-file groups and reproduction command are in `../README.md`; per-output provenance and input hashes are in `../figures/manifest.json`. The user subsequently requested publication on a new branch, `feat/poster-visualizations-review`. No pull request was created and no merge was performed.
