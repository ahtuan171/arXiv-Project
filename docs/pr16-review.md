# PR #16 finalization review

Branch: `feat/02_eda_m2`; reviewed starting at `6b4b0ec`. No merge is performed.
The input sources are the five member folders and combined milestone folder
supplied by the user. Downloaded source IDs, byte counts and SHA-256 hashes are
recorded in [input-sources.json](review-evidence/m2/input-sources.json); no raw Parquet is committed.

## Corrections

- `book/02_m2_parsing.ipynb`: corrected the two-version/four-plus-version
  comparison to **38.54% → 62.27% content elements**, separately
  **48.30% → 73.94% bibliography**, from `m2_dedup_by_versions.csv`. Removed the
  misleading “44% to over 70%” wording that mixed the two series.
- The same chapter no longer attributes the 175-entry difference to empty-key
  filtering. Actual per-paper reconciliation is reported below. It also corrects
  the description of bibliography deduplication: the implementation merges
  records sharing a citation key; it does not unify different keys or rewrite
  all citation commands. The former illustrative key-renaming claim was unsupported.
- Runtime observations are separated from causal explanations. Mixed-source
  proportions and empty rates co-vary with runtime but do not isolate CPU,
  source-size, version-count, or parser-path effects. CPU generation and regex
  explanations are hypotheses without profiling evidence.
- `notebooks/02_eda_m2.ipynb`: accepts an explicit `M2_EDA_INPUT`, runs the
  reconciliation during the existing Parquet audit, marks the unresolved count
  issue in the summary integrity status, and sorts tied coverage examples by ID
  for deterministic selection. No upstream pipeline is rerun.
- `src/scripts/audit_m2_bib_export.py`: read-only column validation, overlapping
  statistics rejection, exact per-publication row counts, empty/duplicate-key
  audits, before/after count deltas, input hashes, and explicit causal limits.
- `book/tests/test_m2_report.py`: regression coverage for the actual ratio-of-sum
  percentages, unsupported empty-key explanations, and overlapping source exports.
- `book/requirements.txt`: adds the exact nbconvert dependency needed by the fresh-kernel reproduction command.
- `README.md`: five-member input inventory, fresh EDA execution, standalone
  reconciliation, test and strict Book-build instructions.
- `book/_data/m2_summary.json`: regenerated from actual inputs. All `m2_metrics`
  and benchmark values are unchanged; the reconciliation evidence/integrity
  qualification and deterministic illustrative sample order are new.
- `docs/review-evidence/m2/` contains test summaries, input hashes, per-paper
  reconciliation, reproducibility metadata and metric comparisons.
  [changed-files.json](review-evidence/m2/changed-files.json) lists the PR paths.

## The 175 entries: verified observations, unresolved upstream cause

Five deduplication-statistics files contain **1,277,115** bibliography entries;
five exported BibTeX Parquets contain **1,276,940**. The comparison covers all
24,721 processed publication IDs and 22,257 publications present in the export.
There are no missing statistics for exported papers, no empty exported citation
keys and no duplicate `(arxiv_id, citation_key)` export keys.

The net **+175** difference is concentrated in **14 publications in Đắc Anh's
range** (`2501.07642–2501.12641`). Six publications contribute +406 CSV-over-export
entries and eight contribute −231 (more Parquet rows than CSV reports).
The exact rows are in
[m2_bib_discrepancies.csv](review-evidence/m2/full-bib-reconciliation/m2_bib_discrepancies.csv).

For example, `2501.08960` reports 341 in statistics but exports 5 (+336), whereas
`2501.10039` reports 1 but exports 139 (−138). A deletion-only export filter
cannot explain both directions. The checked-in consolidation path concatenates
and writes frames without a demonstrated empty-key filter. Before/after row
logs or confirmed same-run artifact lineage are still needed to identify the
upstream mechanism. **The cause is not declared resolved and no missing rows
are invented or adjusted.** Tuấn's separately available scope reconciles exactly
at 229,946, and the member/source and combined Hào exports have the same key set.

## Execution and test results

The actual five-member M2 notebook completed from a new `arxiv-review` kernel
under Python 3.11.17. It consumed 35 existing input files (M1 discovery/download,
M2 statistics/benchmarks, and five BibTeX exports); no crawl, parse, label, or
production fit was run by the EDA. The [source EDA notebook](../notebooks/02_eda_m2.ipynb)
retains the analytical outputs. The archived fresh run has the same cell sources
and numerical findings, with different plot renderings and which tied publications
appear in one illustrative table. The original fresh run and verbose execution,
build and test logs are preserved outside Git in `pr16-m2-original-review.tar.gz`.
The [archive manifest](review-evidence/m2/archive-manifest.json) records its
contents, checksum and original commit.

`python -m unittest discover -s book/tests -v`: **14 passed** (11 existing M1
contract tests and 3 new M2 regressions). `jupyter-book build book
--warningiserror`: **passed**, with forced notebook execution. The HTML artifact
is ignored build output. Book execution consumes the committed summaries.
The [reproducibility record](review-evidence/m2/eda-reproducibility.json)
summarizes the original execution and post-cleanup checks.

An additional, locally supplied recovery test suite outside these PRs' tracked
files was also checked: **34 passed / 12 failed** on both the original PR head
and revised branch in the same environment. Failures include obsolete Session
mocks lacking `mount` and metadata mocks not intercepting the current fetch
path. No production recovery code was changed to conceal those baseline
failures. A strict network-disabled rerun gives **33 passed / 13 failed**, with the
**same failing test IDs on baseline and revision**. The extra failure exposes
a test that otherwise relies on live data. These checks must not be described
as an entirely green repository suite. The [test summary](review-evidence/m2/local-suite-comparison.json) records the
counts and failed test IDs from the archived logs.

## Numerical comparison and poster impact

All existing M2 metric values, per-member benchmark values and four exported
CSV summaries are unchanged. Overall content/bibliography reductions remain
35.20% / 41.42%; multi-version content reduction remains 47.77%. The change is
the correctly separated group discussion and newly exposed per-paper mismatch.
[metric-comparison.json](review-evidence/m2/metric-comparison.json) records the comparison.

The poster's deduplication/completeness/funnel numbers do not need replacement.
Update any poster, Canva or Q&A wording that attributes the 175 entries to an
empty-key filter or explains runtime differences causally. Keep the audited
Parquet denominator separate from pre-export deduplication counts. If owners
later reconcile the 14 source records, regenerate the affected bibliography
statistics before refreshing downstream figures.

No automatic merge is recommended. Human review must decide how to resolve or
explicitly accept the disclosed source-artifact inconsistency and baseline
local-test issues before merging.
