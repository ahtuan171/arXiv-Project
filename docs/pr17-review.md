# PR #17 finalization review

Branch `feat/03_eda_m3` was reviewed starting at `fc9183d` and synchronized
with `main` at `36fa5c2` (the PR #16 merge). Git combined both README reproduction
sections without conflicts. The merged M1/M2 notebooks, outputs, tests, audit
script and M2 evidence are preserved. PR #17 remains open for review.
All five member datasets are now available, including Duy's references/manual
labels from the subsequently supplied folder. No missing-member data was filled
from summaries. Raw Parquets remain outside Git; source URLs, sizes and hashes
are recorded in [input-sources.json](review-evidence/m3/input-sources.json).

## Files and corrections

| Path | Correction |
|---|---|
| `notebooks/03_eda_m3.ipynb` | Replaced duplicated, optimistic checks with explicit audited orchestration and qualified interpretation. Removes cached assertions that absence of paper overlap proves no leakage, that ablation proves no memorization/heuristic dependence, or that predictions checks validate the entire HF dataset. Reports observed results and blockers together. |
| `notebooks/_m3_audit.py` | Required schemas before access; raw and normalized duplicate counts without silent deduplication; collision reports; pipeline-based normalization preserving four/five-digit IDs and legacy archive IDs; explicit missing values; source-label triple matching and independent review evidence; exactly-five-member and per-member quota reconciliation. |
| `notebooks/_m3_experiment.py` | 14-feature supplement separated from production 16; training-only word/character vocabularies and IDF; held-out transform only; pre-join query universe; zero RR for missing candidates/GT; coverage and denominator exports; deterministic implementation/ties. |
| `notebooks/_m3_report.py` | Descriptive pooled predictions, five-member benchmark/importance aggregation, per-member eligibility, error strata with training-scope qualification, and coverage diagnostics. No full-HF-schema claim. |
| `notebooks/run_m3_eda.py` | Fresh kernel, interpreter check, one-thread numerical execution, source/manifest hashes, executed notebook and failure/blocker evidence; rejects nonempty output directories. Exit 2 means completed but review blocked. |
| `notebooks/eda_tests/test_m3_audit.py` | Regression tests for schemas, raw duplicates/collisions, historical/missing IDs, literal `null` citation keys, exact provenance, PENDING review rejection, distinct-member/per-member quotas, held-out vocabulary exclusion missing-query denominator retention, and refusal to certify an unconverged optimizer. |
| `notebooks/requirements-eda-m3.lock.txt` | Exact transitive environment lock for CPython 3.11.17; no optional similarity-library branch. |
| `notebooks/m3-input-manifest.example.json` | Explicit portable file/member bindings, review-evidence inputs and expected historical test-positive denominators. |
| `notebooks/README_m3.md`, `README.md` | Exact inputs, deterministic setup, fresh-run instructions, integrity/blocker semantics and interpretation limits. |
| `book/03_m3_matching.ipynb` | Vietnamese narrative, tables and feature AUC chart built from committed summaries. |
| `book/_toc.yml`, `book/intro.md` | Register and introduce the M3 chapter. |
| `docs/review-evidence/m3/` | Compact final CSV/JSON results, input hashes, audit, coverage totals, execution metadata and test summary. |
| `docs/pr17-review.md` | Review decisions, unresolved curation, prior/final metrics and poster mapping. |

The [file inventory](review-evidence/m3/changed-files.json) lists the complete diff
from the synchronized main. The [archive manifest](review-evidence/m3/archive-manifest.json)
gives the actual local archive location, digest and contents. The archive was
read back and each member verified before removing its tracked copy. It contains
per-query coverage, both executed notebooks, original logs and superseded
diagnostics, including the previous summary and full metric comparison.
The pinned runner can regenerate the detailed current outputs from the
[hashed inputs](review-evidence/m3/input-sources.json).

## Audit findings

All five prediction files were inspected before any deduplication: **zero raw
key duplicates, zero normalized key duplicates and zero normalization collisions**
were observed. The checker nevertheless retains/report duplicates and rejects
ambiguous keys rather than hiding them. Required columns are validated before
any normalization or column access.

The old normalizer padded every modern suffix to five digits and mishandled
some missing values. The replacement reuses `src.utils.normalize_arxiv_id` and
`is_valid_arxiv_id` for pipeline prefix/version rules, handles storage/URL
representations, preserves historical `0704.0001` as distinct from `0704.00010`,
and supports legacy archive identifiers. CSV identifier strings are preserved;
Đắc Anh's legitimate citation key **`null`** must not become NA through pandas'
default token inference.

All **1,058 source manual-label records** match predictions by publication ID,
citation key and normalized ground-truth ID. This is stronger than the former
publication-only tag, but it is not independent proof of human curation. The
available Tuấn review file has **224 PENDING rows** without completed review
metadata; no completed independent review evidence was supplied for the other four members. Therefore
`integrity_status` remains **blocked**, and supplemental numerical results are
marked **completed_provisional**. No review status or reviewer was fabricated.

Exactly five distinct members are checked. The following observed quotas agree
with each member's statistics (coverage comparisons allow only rounding):

| Member | Manual papers / entries | Minimum entries per manual paper | Automatic papers / eligible papers | Recomputed coverage |
|---|---:|---:|---:|---:|
| Toàn — 24120231 | 5 / 199 | 27 | 445 / 3,706 | 12.0076% |
| Tuấn — 24120238 | 5 / 224 | 30 | 388 / 3,229 | 12.0161% |
| Đắc Anh — 24120259 | 5 / 208 | 26 | 1,500 / 2,999 | 50.0167% |
| Duy — 24120295 | 5 / 214 | 26 | 387 / 3,220 | 12.0186% |
| Hào — 24120306 | 5 / 213 | 28 | 350 / 2,915 | 12.0069% |

These are selection/count consistency checks. Human curation is a separate,
currently unresolved requirement. Automatic provenance is named `automatic`,
rather than the misleading `auto_verified`. The previous 19.62% headline was a
mean of already rounded member percentages; do not confuse it with a pooled
coverage fraction or a train/validation/test split fraction.

## Strict supplemental fit and candidate coverage

Training-only fit used **165 training publications** (15 manual plus 150 sampled
automatic), **7,435 training documents**, word vocabulary **31,114** and character
vocabulary **41,442**. Corpus hash and exact paper IDs are saved in
[ablation_reproducibility.json](review-evidence/m3/five-member-run/ablation_reproducibility.json). Validation and test titles use
`transform` only; fitting the supplemental classifier uses training pairs only.
No production model was retrained.

The candidate-query universe is defined before joining metadata/candidates.
All **236 positive test queries** are retained: **116 manual, 120 automatic**.
There are **zero** missing bibliography/candidate pairs and **zero** absent GT
candidates in the supplied test inputs. Coverage also retains all 3,417 training
and 239 validation positive queries selected for this supplemental experiment;
none lack candidates/GT. The archive retains individual query rows. Partition
totals and the test breakdown are committed.
Missing input files are blockers; they are never scored as observed model misses.

The 14 supplemental features exclude the production model's two citation-context
features. Differences from the previous results include strict training-only
IDF, corrected identifier extraction (including legacy IDs), fixed difflib
similarity rather than an environment-dependent optional fallback, explicit
reference-ID tie breaking, and the convergence correction below. Do not attribute every change to TF-IDF fitting alone.

## Optimizer convergence correction

The strict inductive 11-feature configuration emitted a ConvergenceWarning at
the original 500-iteration limit. Its interim score is not certified as the
final result. Only the numerical iteration cap was raised to 5,000; solver
lbfgs, C=1, tol=1e-4, balanced class weights, feature scaling and scoring rules
were retained. No parameter was selected by validation/test performance.
All four finalized fits converge without warnings after **79 / 459 / 661 / 66**
iterations (full / no-ID / no-three-heuristics / author-year).
`ablation_reproducibility.json` records every fit; the runner refuses final
ablation scores if a convergence warning remains. The original warning and
interim max-500 CSV are preserved as superseded diagnostics.

## Previous versus updated metrics

All numbers below are recomputed from the actual five-member inputs. “Updated”
refers to numerical evaluation, not approval of independent human curation.

| Metric | Previous | Updated |
|---|---:|---:|
| Pooled production test MRR@5, all 472 entries | 0.500000 | 0.500000 |
| Pooled production test MRR@5, 236 positive entries | 1.000000 | 1.000000 |
| Learned-model test all-entry MRR, five-member mean | 0.501560 | 0.501560 |
| Full 14-feature supplemental pooled positive MRR | 1.000000 | 1.000000 |
| Without ID — pooled positive MRR | 0.993644 | **0.986582** |
| Without three heuristic features — pooled positive MRR | 0.993644 | **0.989407** |
| Author/year only — pooled positive MRR | 0.966808 | 0.966808 |
| Without ID — manual positive MRR | 0.987069 | 0.987069 |
| Without ID — automatic positive MRR | 1.000000 | **0.986111** |
| Without three heuristics — automatic positive MRR | 1.000000 | **0.991667** |
| ID-exact pairwise ROC-AUC | 0.692954 | **0.702718** |
| Title character TF-IDF ROC-AUC | 0.930161 | **0.930203** |
| Title word TF-IDF ROC-AUC | 0.940914 | **0.940720** |

Other univariate AUC values are unchanged to numerical precision. All pooled
prediction metrics and original five-member model means are unchanged to
1e-12. Production importance means differ only by floating-point roundoff; the
same error-factor counts/ranking outcomes are recovered. Pooled scores and
member means retain their separate definitions. The archived metric-comparison
JSON and CSV record full-precision comparisons.

## Interpretation and remaining blocker

High performance does not prove absence of leakage or memorization. Observed
publication-disjoint splits establish only that particular overlap check.
Even after removing ID exact/title exact/title sequence, token overlap,
containment, author and year features still overlap with automatic labeling
rules. The manually sourced test sample contains only five publications.
All-partition error factors include training examples and are descriptive,
not independent held-out error estimates or causal effects. No-GT entries are
not assumed verified negatives or successful abstentions.

`predictions_table_validation` and
`full_hugging_face_dataset_schema_validation: not_performed` are separate fields.
The latter was never established by checking just prediction columns.

The post-sync notebook completed from a **new kernel** in the pinned environment.
Runner exit **2** records unresolved curation. All ten numerical CSVs, including
the archived per-query files, are byte-identical to the previous clean run.
Parsed summary, fit, audit and coverage JSON are identical as well. See the
[execution status](review-evidence/m3/five-member-run/execution.json) and
[test results](review-evidence/m3/test-results.json).

### Owner actions for curation

The supplied Drive member and milestone folders were checked again. The available
manual-source files agree with prediction labels. The only supplied review file
still contains PENDING rows, and the supplied materials and PR discussion
contained no completed review records or owner attestation.

| Member | Source rows | Evidence needed |
|---|---:|---|
| Toàn — 24120231 | 199 | Supply completed review records covering all 199 source rows. |
| Tuấn — 24120238 | 224 | Complete or supply a completed review for all 224 PENDING rows. Each row needs a reviewer and an actual completed disposition. |
| Đắc Anh — 24120259 | 208 | Supply completed review records covering all 208 source rows. |
| Duy — 24120295 | 214 | Supply completed review records covering all 214 source rows. |
| Hào — 24120306 | 213 | Supply completed review records covering all 213 source rows. |

Use one row per `arxiv_id` and `citation_key`, including reviewed entries without
an ID. Include `verified_id`, an actual `VERIFIED`, `APPROVED` or `CORRECTED`
disposition, and a nonblank `reviewer`. An owner attestation in another format
must identify the reviewer, completion date and process, link the exact label file
revision or SHA-256 and define which rows were reviewed, including corrections.
Have it checked against the exact source rows before binding review evidence.
A blanket assertion or a source label file alone cannot clear the audit.
If a reviewed ID changes, reconcile the affected prediction keys and partitions
first, then trace any impact on training artifacts, candidate coverage and metrics.

**Merge recommendation: BLOCKED** on human-curation evidence. The chapter reports
the numerical findings with that qualification. The existing recovery-suite
failures are tracked separately in the test summary.

## Poster and Canva actions

- **Regenerate figure 04** and its optional/supplementary version from updated
  `feature_auc.csv`; ID-exact and both TF-IDF AUCs changed. Keep the AUC caption
  descriptive across the sampled pair pool, not held-out model ROC-AUC.
- **Regenerate figure 07** and its supplementary original from updated
  `ablation_study.csv`; update pooled/automatic no-ID and no-three-heuristic
  values and any score-drop calculations derived from them.
- **Figure 03 and manual/automatic comparisons (optional 09)** retain their
  numerical counts but need qualified provenance wording. Replace “verified”
  claims unless review evidence is supplied.
- **Figure 06 / Canva headline metrics** remain 0.5000 pooled all-entry and
  1.0000 positive-only. **Figure 05** keeps the separate 0.50156 member mean.
  Counts, model timings, production importance and rank outcomes need no numeric
  replacement, but must retain their aggregation/scope qualifications.
- Remove Canva claims of “100% full HF schema validation,” “no leakage,” “no
  memorization,” or “independence from automatic-labeling heuristics.” Keep the
  production 16 versus supplemental 14 feature distinction and label training-
  inclusive error analysis as descriptive.
- Update any 175-entry filtering/runtime explanation using the M2 review. Poster
  source snapshots, provenance manifests and contact sheets should be refreshed
  together after accepting the corrected statistics; this task does not overwrite
  the separate poster branch or Canva documents.

All canonical sources below are in the [final run directory](review-evidence/m3/five-member-run/).

| Poster consumer | Canonical inputs | Compatibility and update |
|---|---|---|
| Figure 04 and supplementary AUC | `feature_auc.csv` | Same feature index and `roc_auc` columns. Update exact-ID to 0.7027176379 and refresh both title TF-IDF values. |
| Figure 07 and supplementary ablation | `ablation_study.csv`, `metrics_manual_vs_auto.csv`, `test_candidate_coverage.json` | Same ablation columns; use `test_automatic` for the 120 automatic positives. Use the converged values above and mark the experiment provisional. |
| Figure 03 and optional 09 | `m3_summary.json`, `metrics_by_partition.csv`, `metrics_manual_vs_auto.csv` | Use `*_automatic` in CSV and JSON. Derive each source total by summing its train/valid/test counts. Quota metadata now lives under `labelling_quota_summary.per_member` rather than the old `total_auto_*`/ `total_manual_*` fields. Use “manual-source” and “automatic”. |
| Figure 05 and supplementary model comparison | `model_benchmark_5members_mean.csv` | Column contract is unchanged. Keep the five-member mean 0.50156 separate from pooled MRR. |
| Figure 06 and final test statistics | `metrics_by_partition.csv` | Select `test` for pooled 0.5000 on 472 entries and positive-only 1.0000 on 236. Label the other 236 as missing GT. |
| Supplementary importance, errors and system efficiency | `feature_importance_5members.csv`, `error_factors.csv`, `m3_summary.json` | CSV columns are unchanged. The JSON error rows moved from `error_factors` to `error_analysis.rows`. The timing summary now exposes unattributed time. |

The existing poster validator reads legacy keys `*_auto_verified`, flattened
quota totals and `error_factors`. A direct schema-3 swap fails; the existing numerical validator passed when
these three fields were mapped in memory. Adapt the validator and figure
captions along with the data, then refresh the frozen
input hashes and contact sheet. The poster branch and Canva belong to the
separate figure update.
