import json
from pathlib import Path
import sys
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.scripts.audit_m2_bib_export import reconcile


class M2ReviewTests(unittest.TestCase):
    def test_rates_use_actual_summed_counts(self):
        rows = pd.read_csv(ROOT / "book/_data/m2_dedup_by_versions.csv").set_index(
            "ver_group"
        )
        for group, el, bib in [
            ("2 versions", 38.54, 48.30),
            ("4+ versions", 62.27, 73.94),
        ]:
            r = rows.loc[group]
            self.assertAlmostEqual(
                100 * (1 - r.dedup_elements_sum / r.raw_elements_sum), el, delta=0.005
            )
            self.assertAlmostEqual(
                100 * (1 - r.dedup_bib_sum / r.raw_bib_sum), bib, delta=0.005
            )
        text = "".join(
            "".join(c["source"])
            for c in json.loads((ROOT / "book/02_m2_parsing.ipynb").read_text())[
                "cells"
            ]
        )
        self.assertNotIn("từ 44%", text)
        self.assertNotIn("do bước xuất Parquet lọc bỏ", text)

    def test_discrepancy_does_not_establish_empty_key_filtering(self):
        rows, summary = reconcile(
            pd.DataFrame({"arxiv_id": ["2501.17642"], "dedup_bib_count": [3]}),
            pd.DataFrame({"arxiv_id": ["2501.17642"] * 2, "citation_key": ["a", "b"]}),
        )
        self.assertEqual(summary["delta"], 1)
        self.assertEqual(summary["empty_keys_present"], 0)
        self.assertEqual(summary["cause"], "unresolved")
        self.assertEqual(rows.iloc[0].delta_stats_minus_export, 1)

    def test_overlapping_stats_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            reconcile(
                pd.DataFrame(
                    {"arxiv_id": ["2501.17642"] * 2, "dedup_bib_count": [1, 1]}
                ),
                pd.DataFrame({"arxiv_id": ["2501.17642"], "citation_key": ["a"]}),
            )


if __name__ == "__main__":
    unittest.main()
