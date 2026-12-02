# Final poster synchronization review

Source main: `509530151ed6339ade7c99d42c80aea28a9c8db8`, integrated by a clean merge.
All merged M1–M3 EDA and Jupyter Book work is preserved. The unrelated JSONL conversion
script was removed from the branch diff because no poster code uses it.
Local user deletions/untracked files are excluded. No production pipeline or training was run.

Canonical snapshots are byte-for-byte copies of `book/_data/` and
`docs/review-evidence/m3/five-member-run/`; provenance records exact source commits and hashes.
Schema 3 readers use automatic partition keys, per-member quotas, error_analysis.rows,
and explicit unattributed time. Pooled source totals derive from partition statistics and
reconcile against all five member quotas. Numerical identities and full-precision comparisons remain enforced.

Architecture source blobs were verified against their SHA-256. M2 code is unchanged in main.
M3 production code is absent from main; its existing contracts retain commit `46fbf461a46e6c77bb702392c950ad2c12cd5903`.
The architecture remains a description of that 16-feature production revision, distinct from the 14-feature supplement.

## Metric changes (full precision)

| Feature | Previous AUC | Current AUC |
|---|---:|---:|
| year_missing | 0.49804425828990045 | 0.49804425828990045 |
| arxiv_id_exact_match | 0.6929540202322619 | 0.7027176379095488 |
| year_exact_match | 0.7410127250897917 | 0.7410127250897917 |
| author_count_diff | 0.8086486361093359 | 0.8086486361093359 |
| year_abs_diff | 0.8302654572573617 | 0.8302654572573617 |
| title_len_ratio | 0.8908214470974869 | 0.8908214470974869 |
| title_exact_norm | 0.8995375128468653 | 0.8995375128468653 |
| title_char_ngram_cosine | 0.9301607669408758 | 0.9302027331757963 |
| title_seq_ratio | 0.9305250034024547 | 0.9305250034024547 |
| title_word_tfidf_cosine | 0.9409140983007631 | 0.940719939874591 |
| title_jaccard | 0.9413293784022199 | 0.9413293784022199 |
| first_author_match | 0.943175297983452 | 0.943175297983452 |
| title_in_ref_title | 0.9459919619635927 | 0.9459919619635927 |
| author_surname_jaccard | 0.9519664142714207 | 0.9519664142714207 |

| Ablation | Previous manual / automatic / pooled | Current manual / automatic / pooled | Pooled drop from full |
|---|---|---|---:|
| Full (14 đặc trưng) | 1.0 / 1.0 / 1.0 | 1.0 / 1.0 / 1.0 | 0 |
| Bỏ arxiv_id_exact_match (13 đặc trưng) | 0.9870689655172413 / 1.0 / 0.9936440677966102 | 0.9870689655172413 / 0.986111111111111 / 0.9865819209039548 | 0.0134180790960452 |
| Bỏ heuristic gán nhãn (bỏ arxiv_id + title_exact + title_seq) | 0.9870689655172413 / 1.0 / 0.9936440677966102 | 0.9870689655172413 / 0.9916666666666667 / 0.989406779661017 | 0.01059322033898302 |
| Chỉ Tác giả + Năm (5 đặc trưng) | 0.9468390804597702 / 0.9861111111111112 / 0.9668079096045199 | 0.9468390804597702 / 0.9861111111111112 / 0.9668079096045199 | 0.0331920903954801 |

Unchanged: M2 reductions 35.20% / 41.42%; manual-source 25 publications / 1,058 entries,
automatic 3,070 / 163,872, total 3,095 / 164,930. Learned models tie at five-member mean
MRR@5 0.50156, with training times LR 4.35176 s, RF 175.85816 s, LightGBM 17.47708 s.
Pooled test has 10 publications / 472 entries, 236 with GT and 236 without; MRR is
0.5000 over all entries versus 1.0000 over positives. These are different denominators,
not universal matching accuracy or verified abstention.

## Figures and replacement

All 24 current SVG/PNG pairs are regenerated in place. Figures 04 and 07 change numerically;
03 and supplementary 09 change provenance wording. Remaining numerical values and visual
structure are retained. Supplementary 13 derives its timing caption from current source values.
See [exact Canva actions](CANVA_UPDATE.md). Previous assets are retrievable from Git at
`be5e0e8` (original supplementary hashes also verified at `5aab6b6`), with no obsolete duplicates.

Contact sheets: `poster/figures/contact_sheet_compact.png` (10), `contact_sheet.png` (11),
`contact_sheet_all.png` (24), and `supplementary/contact_sheet.png` (13).
Prioritize M3 03–07; use M1/M2 as supporting context. Preserve ivory/black/grayscale,
outlined SVG type, transparency, 450 DPI and compact minimum 10 pt text at 142.24 mm width.
Detailed supplements retain smaller typography and are unsuitable for shrinking into poster panels.

## Limits and review readiness

Human curation remains independently unestablished: integrity_status is blocked and
ablation is completed_provisional. Strong ranking after selected feature removals does not
prove independence from remaining labeling rules or absence of leakage. AUC is sampled-pair,
individual-feature discrimination, not held-out model AUC. Error strata overlap and include
training; all 14 non-rank-1 positives are in training. No full HF dataset schema validation is claimed.
M2's audited 1,276,940-row denominator is separate from 1,277,115 pre-export entries;
the 175-row discrepancy spans 14 publications and its upstream cause is unresolved.
Runtime sums independent runs and cannot establish causal performance explanations.
The upstream baseline suite has disclosed failures in the merged review reports; this task
runs poster checks only and does not claim the repository suite is green.

Poster synchronization is ready for review once the checks below pass; research limitations
remain disclosed and no automatic merge is authorized.

## Executed validation

Both generators completed at 450 DPI, followed by `poster/verify.py` (exit 0).
The verifier checks canonical source blobs, current input hashes, archived Git asset hashes,
cross-export numeric identities, all 24 PNG/SVG dimensions/transparency/DPI/palette/outlined fonts,
and 11 compact payload/layout records (zero text overlaps or bounds violations; minimum 10 pt).
Supplementary generator bounds checks passed; its smaller analytical typography is preserved.
Compact, supplementary and all-24 contact sheets were visually inspected, as were individual
ablation and label-source panels. A crowded supplementary header was wrapped and regenerated.
No visible clipping or overlaps remained in those inspections.
Machine-readable evidence: `poster/review/validation.json` and `poster/figures/validation.json`.
Source/document whitespace check passed excluding generated SVG path whitespace.
