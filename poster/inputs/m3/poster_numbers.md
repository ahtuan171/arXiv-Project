# Final poster numbers

Canonical source: main `509530151ed6339ade7c99d42c80aea28a9c8db8`.
All tables below copy full-precision committed CSV values; displayed figure labels round them.

Manual-source: 25 publications / 1,058 entries; automatic: 3,070 / 163,872.
Total: 3,095 publications / 164,930 entries. Human curation remains independently unestablished;
audit integrity is blocked and the supplemental experiment is completed_provisional.
Production models use 16 features; the converged training-only TF-IDF supplement uses 14.

Test: 10 publications, 472 entries; 236 with GT, 236 without GT.
All-entry MRR@5 = 0.5000 (472 denominator); positive-only = 1.0000 (236 denominator).
Missing GT receives zero in the all-entry metric; it is neither a verified negative nor correct abstention.
The learned-model five-member mean is separately 0.50156; training times are LR 4.35176 s,
RF 175.85816 s, LightGBM 17.47708 s. LR is the fastest trained model at equal reported mean score.

M2: reductions remain 35.20% content / 41.42% bibliography. Completeness denominator:
1,276,940 audited Parquet entries, distinct from 1,277,115 pre-export entries.
The 175-entry difference spans 14 publications; upstream cause is unresolved.

## metrics_by_partition.csv

```csv
,publications,entries,positive_entries,no_groundtruth,MRR@5_all,MRR@5_pos,Hit@1_pos,Hit@3_pos,Hit@5_pos
train,3075,163939,55770,108169,0.3401448099598021,0.9998744844898692,0.9997489689797382,1.0,1.0
valid,10,519,239,280,0.4605009633911368,1.0,1.0,1.0,1.0
test,10,472,236,236,0.5,1.0,1.0,1.0,1.0
ALL,3095,164930,56245,108685,0.34098102225186444,0.9998755444928438,0.9997510889856877,1.0,1.0
```

## metrics_manual_vs_auto.csv

```csv
,publications,entries,positive_entries,no_groundtruth,MRR@5_all,MRR@5_pos,Hit@1_pos,Hit@3_pos,Hit@5_pos
train_manual,15,624,317,307,0.5080128205128205,1.0,1.0,1.0,1.0
train_automatic,3060,163315,55453,107862,0.33950341364847075,0.9998737669738337,0.9997475339476674,1.0,1.0
valid_manual,5,215,116,99,0.5395348837209303,1.0,1.0,1.0,1.0
valid_automatic,5,304,123,181,0.40460526315789475,1.0,1.0,1.0,1.0
test_manual,5,219,116,103,0.5296803652968036,1.0,1.0,1.0,1.0
test_automatic,5,253,120,133,0.4743083003952569,1.0,1.0,1.0,1.0
```

## model_benchmark_5members_mean.csv

```csv
model,candidate_recall_at_20,train_mrr_at_5,valid_mrr_at_5,test_mrr_at_5,valid_mrr_at_5_pos,test_mrr_at_5_pos,test_hit_at_1,test_hit_at_5,train_time_sec,inference_latency_ms,peak_ram_mb
Baseline 1: TF-IDF Cosine,0.95272,0.3218,0.45343999999999995,0.49274000000000007,0.96466,0.98464,0.9817,0.99032,0.0,0.21749999999999997,2816.4
Logistic Regression,0.95272,0.34916,0.47186000000000006,0.50156,1.0,1.0,1.0,1.0,4.3517600000000005,0.25822,2827.7419999999997
Random Forest,0.95272,0.34916,0.47186000000000006,0.50156,1.0,1.0,1.0,1.0,175.85816,0.36066000000000004,2932.358
LightGBM,0.95272,0.34922,0.47186000000000006,0.50156,1.0,1.0,1.0,1.0,17.47708,0.42535999999999996,2940.8019999999997
```

## feature_auc.csv

```csv
,roc_auc
year_missing,0.49804425828990045
arxiv_id_exact_match,0.7027176379095488
year_exact_match,0.7410127250897917
author_count_diff,0.8086486361093359
year_abs_diff,0.8302654572573617
title_len_ratio,0.8908214470974869
title_exact_norm,0.8995375128468653
title_char_ngram_cosine,0.9302027331757963
title_seq_ratio,0.9305250034024547
title_word_tfidf_cosine,0.940719939874591
title_jaccard,0.9413293784022199
first_author_match,0.943175297983452
title_in_ref_title,0.9459919619635927
author_surname_jaccard,0.9519664142714207
```

## ablation_study.csv

```csv
Cấu hình Ablation,Số features,Test MRR@5_pos (All),Test Hit@1_pos (All),Test MRR@5_pos (Manual),Test MRR@5_pos (Auto)
Full (14 đặc trưng),14,1.0,1.0,1.0,1.0
Bỏ arxiv_id_exact_match (13 đặc trưng),13,0.9865819209039548,0.9830508474576272,0.9870689655172413,0.986111111111111
Bỏ heuristic gán nhãn (bỏ arxiv_id + title_exact + title_seq),11,0.989406779661017,0.9872881355932204,0.9870689655172413,0.9916666666666667
Chỉ Tác giả + Năm (5 đặc trưng),5,0.9668079096045199,0.940677966101695,0.9468390804597702,0.9861111111111112
```

## Pooled ablation drops from full

- Full (14 đặc trưng): 0 MRR.
- Bỏ arxiv_id_exact_match (13 đặc trưng): 0.0134180790960452 MRR.
- Bỏ heuristic gán nhãn (bỏ arxiv_id + title_exact + title_seq): 0.010593220338983 MRR.
- Chỉ Tác giả + Năm (5 đặc trưng): 0.0331920903954801 MRR.
