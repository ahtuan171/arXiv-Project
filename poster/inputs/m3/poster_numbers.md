# Số liệu tổng hợp Milestone 3 cho Poster Portrait A2

- Predictions: 164,930 entries (3,095 bài) | positive: 56,245 | no_gt: 108,685
- Kiểm tra Schema Hugging Face passed: True
- Test MRR@5 (positive-only) = 1.0000 | Test MRR@5 (all labeled) = 0.5000 | Hit@1 = 1.0000 | Hit@5 = 1.0000
- Định mức gán nhãn (5 TV): 25 bài manual (1,058 entries, min=26/bài) | 3,070 bài auto (TB 19.62%) | Đạt chuẩn đề: True
- Hiệu năng M3 (cộng 5 lượt chạy): 45.7 phút | Peak RAM: 5,560.3 MB | Final Parquet: 5.79 MB

## Kết quả theo phân vùng

       publications    entries  positive_entries  no_groundtruth  MRR@5_all  MRR@5_pos  Hit@1_pos  Hit@3_pos  Hit@5_pos
train      3,075.00 163,939.00         55,770.00      108,169.00     0.3401     0.9999     0.9997     1.0000     1.0000
valid         10.00     519.00            239.00          280.00     0.4605     1.0000     1.0000     1.0000     1.0000
test          10.00     472.00            236.00          236.00     0.5000     1.0000     1.0000     1.0000     1.0000
ALL        3,095.00 164,930.00         56,245.00      108,685.00     0.3410     0.9999     0.9998     1.0000     1.0000

## So sánh 4 mô hình (TB 5 thành viên)

                           valid_mrr_at_5_pos  test_mrr_at_5_pos  valid_mrr_at_5  test_mrr_at_5  train_time_sec
model                                                                                                          
Baseline 1: TF-IDF Cosine              0.9647             0.9846          0.4534         0.4927          0.0000
Logistic Regression                    1.0000             1.0000          0.4719         0.5016          4.3518
Random Forest                          1.0000             1.0000          0.4719         0.5016          175.86
LightGBM                               1.0000             1.0000          0.4719         0.5016           17.48

## Top Feature Importance (TB 5 thành viên)

                feature  importance_mean  importance_std_across_members  members_present
   arxiv_id_exact_match           0.0388                         0.0611                5
        title_seq_ratio           0.0012                         0.0017                5
title_char_ngram_cosine           0.0000                         0.0000                5
       title_exact_norm           0.0000                         0.0000                5
        title_len_ratio           0.0000                         0.0000                5
 author_surname_jaccard           0.0000                         0.0000                5
          title_jaccard           0.0000                         0.0000                5
     first_author_match           0.0000                         0.0000                5
          year_abs_diff           0.0000                         0.0000                5
       year_exact_match           0.0000                         0.0000                5

## Tách riêng Manual vs Auto (đủ 5/5 thành viên)

                     publications    entries  positive_entries  no_groundtruth  MRR@5_all  MRR@5_pos  Hit@1_pos  Hit@3_pos  Hit@5_pos
train_manual                15.00     624.00            317.00          307.00     0.5080     1.0000     1.0000     1.0000     1.0000
train_auto_verified      3,060.00 163,315.00         55,453.00      107,862.00     0.3395     0.9999     0.9997     1.0000     1.0000
valid_manual               5.0000     215.00            116.00           99.00     0.5395     1.0000     1.0000     1.0000     1.0000
valid_auto_verified        5.0000     304.00            123.00          181.00     0.4046     1.0000     1.0000     1.0000     1.0000
test_manual                5.0000     219.00            116.00          103.00     0.5297     1.0000     1.0000     1.0000     1.0000
test_auto_verified         5.0000     253.00            120.00          133.00     0.4743     1.0000     1.0000     1.0000     1.0000

## Ablation Study (trên 10 bài Test: 5 Manual + 5 Auto)

                                            Cấu hình Ablation  Số features  Test MRR@5_pos (All)  Test Hit@1_pos (All)  Test MRR@5_pos (Manual)  Test MRR@5_pos (Auto)
                                          Full (14 đặc trưng)           14                1.0000                1.0000                   1.0000                 1.0000
                       Bỏ arxiv_id_exact_match (13 đặc trưng)           13                0.9936                0.9915                   0.9871                 1.0000
Bỏ heuristic gán nhãn (bỏ arxiv_id + title_exact + title_seq)           11                0.9936                0.9915                   0.9871                 1.0000
                              Chỉ Tác giả + Năm (5 đặc trưng)            5                0.9668                0.9407                   0.9468                 0.9861

## Pairwise ROC-AUC của 14 đặc trưng

                         roc_auc
author_surname_jaccard    0.9520
title_in_ref_title        0.9460
first_author_match        0.9432
title_jaccard             0.9413
title_word_tfidf_cosine   0.9409
title_seq_ratio           0.9305
title_char_ngram_cosine   0.9302
title_exact_norm          0.8995
title_len_ratio           0.8908
year_abs_diff             0.8303
author_count_diff         0.8086
year_exact_match          0.7410
arxiv_id_exact_match      0.6930
year_missing              0.4980
