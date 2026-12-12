"""Smoke tests for the bundled, fixed data snapshots."""
from pathlib import Path
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"


class ReplicationOutputsTest(unittest.TestCase):
    def test_historical_data_checks(self):
        checks = pd.read_csv(OUTPUT / "rr_data_checks.csv").iloc[0]
        self.assertEqual(int(checks["rows"]), 1275)
        self.assertEqual(int(checks["countries"]), 20)
        self.assertEqual(int(checks["complete_debt_growth_rows"]), 1175)
        self.assertEqual(int(checks["duplicate_country_years"]), 0)
        self.assertEqual(int(checks["source_bucket_mismatches"]), 0)

    def test_high_debt_hap_retabulation(self):
        summary = pd.read_csv(OUTPUT / "rr_bucket_summary.csv")
        high = summary.loc[summary["bucket"] == ">90%"].iloc[0]
        self.assertEqual(int(high["complete_country_years"]), 110)
        self.assertAlmostEqual(float(high["mean_growth_pct"]), 2.1679717, places=5)

    def test_wdi_snapshot_outputs_exist(self):
        summary = pd.read_csv(OUTPUT / "wdi_bucket_summary.csv")
        high = summary.loc[summary["bucket"] == ">90%"].iloc[0]
        self.assertEqual(int(high["country_years"]), 219)
        self.assertTrue((ROOT / "data" / "wdi_snapshot_1970_2024.csv").exists())
        self.assertTrue((ROOT / "data" / "wdi_snapshot_1970_2024_metadata.json").exists())


if __name__ == "__main__":
    unittest.main()
