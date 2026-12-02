import sys
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "notebooks")]
from _m3_audit import (
    normalize_id,
    audit_table,
    add_rank,
    verify_label_membership,
    verify_manual,
    quotas,
    run_audit,
)
from _m3_experiment import fit_vectorizers, score_queries, fit_classifier


def pred_row(**changes):
    row = dict(
        arxiv_id="2501.12345",
        citation_key="key",
        partition="test",
        groundtruth_arxiv_id="0704.0001",
        **{f"cand_{i}": None for i in range(1, 6)},
    )
    row.update(changes)
    return row


class IDAndSchemaTests(unittest.TestCase):
    def test_canonical_historical_and_missing(self):
        for raw, expected in [
            ("arXiv:0704.0001v2", "0704.0001"),
            ("2501_12345v3", "2501.12345"),
            ("hep-th_9901001v2", "hep-th/9901001"),
            ("https://arxiv.org/abs/0704.0001v1", "0704.0001"),
        ]:
            self.assertEqual(normalize_id(raw), expected)
        self.assertNotEqual(normalize_id("0704.0001"), normalize_id("0704.00010"))
        for raw in [None, np.nan, pd.NA, "nan", "<NA>", ""]:
            self.assertIsNone(normalize_id(raw))
        with self.assertRaisesRegex(ValueError, "Invalid"):
            normalize_id("2501.12")

    def test_exactly_five_distinct_members_required(self):
        import tempfile, json

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"members": [{"member_id": "same"}] * 5}))
            report, _, _ = run_audit(manifest, root / "out")
            self.assertTrue(
                any("Exactly five distinct" in b for b in report["blockers"])
            )

    def test_literal_null_citation_key_is_preserved(self):
        from io import StringIO

        frame = pd.read_csv(
            StringIO("arxiv_id,citation_key,groundtruth_arxiv_id\n2501.12345,null,\n"),
            dtype=str,
            keep_default_na=False,
        )
        normalized, _ = audit_table(frame, "manual_labels", "member")
        self.assertEqual(normalized.citation_key.tolist(), ["null"])
        self.assertIsNone(normalized.groundtruth_arxiv_id.iloc[0])

    def test_required_columns_before_access(self):
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            audit_table(
                pd.DataFrame({"arxiv_id": ["2501.12345"]}), "predictions", "member"
            )

    def test_raw_duplicates_and_normalization_collisions_retained(self):
        frame = pd.DataFrame(
            [pred_row(arxiv_id="arXiv:2501.12345v1"), pred_row(), pred_row()]
        )
        normalized, audit = audit_table(frame, "predictions", "member")
        self.assertEqual(len(normalized), 3)
        self.assertEqual(audit["raw_duplicate_keys"], 1)
        self.assertEqual(audit["normalized_duplicate_keys"], 2)
        self.assertTrue(audit["normalization_collisions"])

    def test_missing_gt_is_distinct_from_top5_miss(self):
        frame = add_rank(
            pd.DataFrame(
                [
                    pred_row(groundtruth_arxiv_id=None),
                    pred_row(),
                    pred_row(cand_2="arXiv:0704.0001v2"),
                ]
            )
        )
        self.assertEqual(frame["rank"].tolist(), [-1, 0, 2])
        self.assertEqual(frame.rr.tolist(), [0, 0, 0.5])


class ProvenanceTests(unittest.TestCase):
    def test_same_publication_is_not_sufficient_manual_provenance(self):
        pred = pd.DataFrame([pred_row()])
        labels = pd.DataFrame(
            [
                dict(
                    arxiv_id="2501.12345",
                    citation_key="other",
                    groundtruth_arxiv_id="0704.0001",
                )
            ]
        )
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify_label_membership(pred, labels)
        labels.loc[0, "citation_key"] = "key"
        labels.loc[0, "groundtruth_arxiv_id"] = "0704.0002"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify_label_membership(pred, labels)

    def test_pending_review_does_not_establish_curation(self):
        pred = pd.DataFrame([pred_row()])
        labels = pred[["arxiv_id", "citation_key", "groundtruth_arxiv_id"]]
        review = pd.DataFrame(
            [
                dict(
                    arxiv_id="2501.12345",
                    citation_key="key",
                    verified_id="0704.0001",
                    review_status="PENDING",
                    reviewer="",
                )
            ]
        )
        _, membership = verify_label_membership(pred, labels)
        self.assertFalse(membership["human_curation_verified"])
        with self.assertRaisesRegex(ValueError, "curation not established"):
            verify_manual(pred, labels, review)
        review.loc[0, ["review_status", "reviewer"]] = ["VERIFIED", "reviewer A"]
        tagged, evidence = verify_manual(pred, labels, review)
        self.assertTrue(evidence["all_reviewed"])
        review.loc[0, "verified_id"] = "0704.0002"
        with self.assertRaisesRegex(ValueError, "GT/key conflict"):
            verify_manual(pred, labels, review)
        self.assertEqual(tagged.label_source.tolist(), ["manual"])

    def test_each_member_quota_not_aggregate_averages(self):
        labels = pd.DataFrame(
            [
                dict(
                    arxiv_id="2501.12345",
                    citation_key=str(i),
                    groundtruth_arxiv_id=None,
                )
                for i in range(100)
            ]
        )
        claim = pd.DataFrame(
            [
                dict(
                    manual_papers=5,
                    min_manual_entries_per_paper=20,
                    manual_total_entries=100,
                    manual_positives=0,
                    auto_papers=1,
                    auto_coverage_pct=100,
                    auto_total_entries=1,
                    auto_positives=0,
                )
            ]
        )
        pred = labels.copy()
        bib = pd.DataFrame({"arxiv_id": ["2501.12345", "2501.12346"]})
        refs = bib.copy()
        with self.assertRaisesRegex(ValueError, "manual quota failed"):
            quotas(pred, labels, bib, refs, claim)


class InductiveAndCoverageTests(unittest.TestCase):
    def test_heldout_tokens_cannot_enter_vocabulary(self):
        q = pd.DataFrame(
            {
                "arxiv_id": ["2501.12345", "2501.12346"],
                "partition": ["train", "test"],
                "title_n": ["training tokens", "heldoutuniqueword"],
            }
        )
        refs = pd.DataFrame(
            {
                "arxiv_id": ["2501.12345", "2501.12346"],
                "title_n": ["training reference", "heldoutrefunique"],
            }
        )
        word, _, evidence = fit_vectorizers(q, refs)
        self.assertNotIn("heldoutuniqueword", word.vocabulary_)
        self.assertNotIn("heldoutrefunique", word.vocabulary_)
        self.assertEqual(evidence["fit_publications"], ["2501.12345"])
        self.assertEqual(word.transform(["heldoutuniqueword"]).nnz, 0)

    def test_unconverged_fit_is_not_certified(self):
        import warnings
        from unittest.mock import patch
        from sklearn.exceptions import ConvergenceWarning

        class FailedOptimizer:
            n_iter_ = np.array([5000])

            def __init__(self, **kwargs):
                pass

            def fit(self, X, y):
                warnings.warn("iteration limit", ConvergenceWarning)
                return self

        with patch("_m3_experiment.LogisticRegression", FailedOptimizer):
            _, report = fit_classifier(
                pd.DataFrame({"feature": [0, 1], "y": [0, 1]}), ["feature"]
            )
        self.assertFalse(report["converged"])
        self.assertEqual(report["iterations"], 5000)

    def test_queries_without_candidate_pairs_remain_zero_in_denominator(self):
        scored = pd.DataFrame(
            [
                dict(
                    arxiv_id="2501.12345",
                    citation_key="hit",
                    ref_arxiv_id="0704.0001",
                    score=0.9,
                    y=1,
                ),
                dict(
                    arxiv_id="2501.12345",
                    citation_key="missing_gt_candidate",
                    ref_arxiv_id="0704.0002",
                    score=0.8,
                    y=0,
                ),
            ]
        )
        universe = pd.DataFrame(
            [
                dict(arxiv_id="2501.12345", citation_key=k, label_source="manual")
                for k in ["hit", "no_pairs", "missing_gt_candidate"]
            ]
        )
        result = score_queries(scored, universe)
        self.assertEqual(len(result), 3)
        self.assertEqual(result.rr.tolist(), [1, 0, 0])
        self.assertAlmostEqual(result.rr.mean(), 1 / 3)


if __name__ == "__main__":
    unittest.main()
