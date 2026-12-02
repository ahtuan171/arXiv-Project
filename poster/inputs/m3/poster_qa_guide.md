# Poster Q&A

**Why are test scores 0.5000 and 1.0000?** The first divides reciprocal-rank sum by all 472 entries; the second divides by the 236 entries with ground-truth IDs. Neither establishes universal matching accuracy. The other 236 have missing GT, not verified negative labels or demonstrated abstention.

**Why is model comparison 0.50156?** It is an unweighted five-member mean, distinct from pooled predictions. Learned models tie at that mean; LR trains fastest (4.35176 s versus RF 175.85816 s and LightGBM 17.47708 s). This does not prove universal superiority.

**Were labels human verified?** The 1,058 manual-source records match source labels by publication, citation key and normalized GT ID. Independent human curation is not established; audit integrity remains blocked. Counts reconcile across all five members, but that does not certify curation.

**What does AUC measure?** Individual feature discrimination across a sampled mixed-partition pair pool. It is not held-out model ROC-AUC. Use all 14 canonical feature rows.

**What does ablation show?** The converged 14-feature supplement fits word/character TF-IDF on training data only. Positive-only pooled scores are 1.0000 full, 0.9866 without ID, 0.9894 without three heuristic features, and 0.9668 author/year. Strong ranking persists after selected removals. Overlap with other labeling rules and unresolved human curation prevent claims of heuristic independence or absence of leakage. Production models use 16 features.

**What was validated?** Prediction-table schemas and observed provenance checks, not the entire Hugging Face dataset schema. Paper-level separation and training-only vectorization address specific risks; they do not prove absence of all leakage.

**What do errors and runtime mean?** Error strata overlap and include training predictions; all 14 rank-2 positives occur in training. Timing sums five independent runs: 2741.7544 s wall time, including 243.3913 s unattributed time. Do not invent a cause or assign it to another stage.

**Why do M2 entry totals differ?** Completeness uses 1,276,940 audited Parquet rows; pre-export statistics report 1,277,115. The 175-entry difference is concentrated in 14 publications and its upstream cause is unresolved. Empty citation-key filtering is not an established explanation. Runtime differences are descriptive, not a controlled causal comparison.
