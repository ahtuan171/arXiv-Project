# Canva replacement instructions

Do not change Canva automatically. Upload current SVGs (or transparent 450 DPI PNGs) from `poster/figures/`.
Keep aspect ratios and at least 142.24 mm width for compact figures; paper color `#F5F3EC`.

| Figure | Old → current | Action |
|---|---|---|
| 04 feature AUC | arxiv_id_exact_match: 0.6929540202322619 → 0.7027176379095488; title_word_tfidf_cosine: 0.9409140983007631 → 0.940719939874591; title_char_ngram_cosine: 0.9301607669408758 → 0.9302027331757963 | Replace `priority/04_m3_feature_auc.svg`, and its supplementary counterpart if used; use the complete 14-feature chart. Exact old values are recorded in the review report. |
| 07 ablation | No-ID automatic 1.0000 → 0.9861, pooled 0.9936 → 0.9866; no-three automatic 1.0000 → 0.9917, pooled 0.9936 → 0.9894 | Replace `priority/07_m3_ablation.svg` and its supplementary counterpart. Full remains 1.0000; author/year pooled remains 0.9668. |
| 03 construction | Counts unchanged: manual-source 25/1,058; automatic 3,070/163,872 | Replace chart for manual-source terminology and unresolved human-curation note. |
| Supplementary 09 | Counts/scores unchanged | Replace `supplementary/optional/09_m3_label_source_mrr.svg` for provenance wording. |
| Supplementary 13 | Wall sum 2741.7544 s; unattributed 243.3913 s | Use refreshed asset; retain summed-run scope, no causal overhead claim. |
| 01, 01b, 02, 05, 06, 14, 15, 16; supplementary 08, 10, 11, 12 | Numeric results unchanged | Existing composition can remain. Replace if its surrounding text makes unsupported claims. Diagram 16 refers to recorded production code, not the supplement. |

Correct surrounding text: pairwise AUC is individual-feature discrimination on sampled pairs, not held-out model AUC.
Label the ablation “converged training-only TF-IDF supplement (14 features), provisional”; production uses 16.
Strong ranking persists after selected heuristic-feature removals, with other rule overlap and human-curation limitations.
Use pooled drops 0.0134180790960452, 0.01059322033898302, 0.0331920903954801 (no ID, no three, author/year respectively).

Keep 05's five-member mean 0.50156 separate from 06's pooled all-entry 0.5000 / 472 entries and positive-only 1.0000 / 236 entries.
The 236 missing-GT entries are not verified negatives or successful abstentions. LR's 4.35176 s training time is an efficiency advantage at equal reported mean score, not universal superiority.
Remove claims of full HF schema validation, proven no leakage, heuristic independence, or verified human curation.
M2 completeness uses 1,276,940 audited rows; 1,277,115 is pre-export. The 175-row difference spans 14 publications; cause remains unresolved, not established empty-key filtering.
