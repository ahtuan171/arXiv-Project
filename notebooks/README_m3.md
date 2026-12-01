# Reproduce audited M3 EDA

Use the existing outputs of all **five distinct members**, not a concatenated
summary or an inferred filename/member mapping. No crawling, parsing, automatic
labeling, or production model training is performed by this workflow. Only the
four supplemental logistic-regression ablations are refitted, with train-only
TF-IDF, when all numerical inputs pass the audit.

## Environment

Use CPython **3.11.17** and the complete transitive lock, independently of the
pipeline's broad dependency ranges:

```sh
uv venv --python 3.11.17 /tmp/arxiv-eda
uv pip install --python /tmp/arxiv-eda/bin/python -r notebooks/requirements-eda-m3.lock.txt
/tmp/arxiv-eda/bin/python -m ipykernel install --prefix /tmp/arxiv-eda \
  --name arxiv-review --display-name 'arXiv EDA review'
/tmp/arxiv-eda/bin/python -m unittest discover -s notebooks/eda_tests -v
```

There is no optional RapidFuzz fallback: sequence similarity uses
`difflib.SequenceMatcher` consistently. The clean-kernel runner fixes the hash
seed and BLAS/OpenMP threads. Ranking ties are broken deterministically by
reference ID; this is recorded when comparing against the previous notebook's
unspecified tie order. Do not attribute every metric change solely to IDF fitting.

## Input manifest

Copy `m3-input-manifest.example.json` next to the input directories, set each
path to the exact corresponding member file, and inspect the bindings. Paths
are relative to the manifest location, or may be absolute. Each of the five
members must supply:

- `predictions`: publication ID, citation key, partition, nullable GT ID, cand_1–5.
- `bibtex`: publication/key, title, authors, year, URL, DOI, journal.
- `references`: publication/reference IDs, reference title/authors/date.
- `manual_labels`: actual source publication/key/GT rows; no suggested-ID fallback.
- `manual_review`: independent review evidence with publication/key, `verified_id`,
  `review_status` (`VERIFIED`, `APPROVED`, or `CORRECTED`), and nonempty `reviewer`.
- One per-member labeling statistics row, four-model benchmark, 16-feature
  permutation importance, and one system benchmark row.

Canonical source-label triple agreement is reported separately from human
curation. If review evidence is absent or PENDING, the run remains **blocked for
approval**, even when source-label metrics and the provisional ablation can be
computed. No review status is fabricated. If a different curated-label format
is used, document the review/attestation evidence before changing this contract.

All identifier CSV columns are read as strings with NA-token inference disabled;
GT blank/missing values are normalized explicitly. This preserves a legitimate
citation key such as the literal `null`. Modern YYMM.NNNN historical identifiers
retain four digits; YYMM.NNNNN retains five; legacy archive IDs and pipeline
prefix/version/storage aliases are handled without padding or truncating IDs.

## Clean execution

From the repository root, use a **new empty output directory for every run**:

```sh
/tmp/arxiv-eda/bin/python notebooks/run_m3_eda.py \
  --manifest /absolute/path/m3-input-manifest.json \
  --output /absolute/path/new-empty-m3-run
```

The runner creates a fresh kernel using the pinned interpreter, executes the
notebook, and saves its outputs even on failure. Exit 0 means inputs validated
and notebook completed for human review; exit 2 means the notebook completed
but review blockers remain; exit 1 means an execution failure. None of these
commands merges a PR. Input hashes, exact package versions, source hashes,
executed notebook and execution status are saved with the CSV/JSON summaries.
Existing output directories are rejected so stale ablation files cannot look
like fresh results.

Prediction metrics may be saved descriptively even when provenance is blocked.
The integrity status in `m3_summary.json` and `input_audit.json` must accompany
such values. Predictions-table checks are not full Hugging Face schema
validation. Benchmark scores are unweighted five-member means, whereas final
prediction MRR is pooled by entries.

The supplemental experiment fits vocabulary **and IDF** on training queries and
references only, then transforms validation/test titles. Sampling retains all
manual/validation/test publications plus at most 150 automatic training papers
(seed 42). Candidate coverage uses the pre-join positive query universe. Missing
bibliography/candidate rows and missing GT candidates receive RR=0; a missing
reference **input file** is instead a data blocker, not an observed model miss.
The expected historical positive test denominators are 116 manual, 120 automatic,
236 pooled; any discrepancy is reported rather than forcing these counts.

The 11-feature ablation hit the original 500-iteration optimization limit.
The finalized fit raises only the numerical iteration cap to 5,000, retaining
lbfgs, C=1, tol=1e-4, balanced classes, raw feature scaling and the same scoring
rules. It records iterations/warnings per configuration and refuses to export
final ablation scores if any fit has a ConvergenceWarning. Iteration changes
are based on training convergence, not held-out metric selection.

Fourteen supplemental features exclude the production model's two citation
context features. Removing ID/title-exact/title-sequence still leaves title,
author and year features overlapping the automatic labeling rules. High scores
do not prove independence, absence of memorization/leakage, or generalization
beyond the small manually labeled test sample. All-partition error analysis is
descriptive and includes training examples.

The [M3 chapter](../book/03_m3_matching.ipynb) reads the committed summaries in
[the final evidence directory](../docs/review-evidence/m3/five-member-run). Build
the report with `jupyter-book build book --warningiserror` from the repository root.
It needs the Book environment and committed summaries, without rerunning the EDA.
The [archive manifest](../docs/review-evidence/m3/archive-manifest.json) identifies
the original detailed records. See the [review report](../docs/pr17-review.md)
for execution, curation and poster compatibility.
