"""Dashboard source data reconciliation and mismatch simulation."""

import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "data" / "reports"



if __package__:
    from .python_pipeline_fixture import build_workspace
else:
    from python_pipeline_fixture import build_workspace

class TestPythonReconciliation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fixture_root = build_workspace(cls.addClassCleanup, detection=True)

        cls.raw = pd.read_csv(
            cls.fixture_root / "data" / "raw" / "Transactions.csv"
        )

        cls.cleaned = pd.read_csv(
            cls.fixture_root / "data" / "cleaned" / "Transactions.csv"
        )

        cls.risk = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "transaction_risk_scores.csv"
        )

        cls.alerts = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "suspicious_activity_alerts.csv"
        )

        cls.suspicious = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "suspicious_transactions.csv"
        )

        cls.summary = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "processing_summary.csv"
        )

    def test_01_transaction_count_reconciliation(self):

        summary = self.summary.set_index(
            "dataset"
        ).loc["Transactions"]

        self.assertEqual(len(self.raw), 30000)
        self.assertEqual(len(self.cleaned), 29561)
        self.assertEqual(len(self.risk), 29561)

        self.assertEqual(
            len(self.raw),
            len(self.cleaned) + summary["rejected_records"]
        )

        print("\nCHECK 01: Transaction reconciliation")
        print("Raw transactions:", len(self.raw))
        print("Rejected transactions:",
              summary["rejected_records"])
        print("Cleaned transactions:", len(self.cleaned))
        print("Dashboard source records:", len(self.risk))
        print("RESULT: PASS")

    def test_02_dashboard_mismatch_simulation(self):

        expected_count = len(self.cleaned)

        incorrect_dashboard = pd.concat(
            [self.risk, self.risk.iloc[:10]],
            ignore_index=True
        )

        incorrect_count = len(incorrect_dashboard)

        self.assertNotEqual(
            incorrect_count, expected_count
        )

        corrected = incorrect_dashboard.drop_duplicates(
            subset=["transaction_id"]
        )

        self.assertEqual(
            len(corrected), expected_count
        )

        self.assertEqual(
            set(corrected["transaction_id"]),
            set(self.cleaned["transaction_id"])
        )

        print("\nCHECK 02: Dashboard mismatch simulation")
        print("Expected transaction count:", expected_count)
        print("Incorrect dashboard count:", incorrect_count)
        print("Duplicate records introduced: 10")
        print("Mismatch detected: PASS")
        print("Corrected dashboard count:", len(corrected))
        print("RESULT: PASS")

    def test_03_suspicious_transaction_reconciliation(self):

        unique_alert_ids = set(
            self.alerts["transaction_id"]
        )

        suspicious_ids = set(
            self.suspicious["transaction_id"]
        )

        flagged_ids = set(
            self.risk.loc[
                self.risk["is_suspicious"] == 1,
                "transaction_id"
            ]
        )

        self.assertEqual(unique_alert_ids, suspicious_ids)
        self.assertEqual(unique_alert_ids, flagged_ids)

        print("\nCHECK 03: Suspicious activity reconciliation")
        print("Total rule alerts:", len(self.alerts))
        print("Unique suspicious transactions:",
              len(unique_alert_ids))
        print("Dashboard suspicious count:",
              len(flagged_ids))
        print("RESULT: PASS")

    def test_04_transaction_status_reconciliation(self):

        cleaned_counts = self.cleaned[
            "transaction_status"
        ].value_counts().to_dict()

        risk_counts = self.risk[
            "transaction_status"
        ].value_counts().to_dict()

        self.assertEqual(cleaned_counts, risk_counts)

        self.assertEqual(
            sum(risk_counts.values()), len(self.risk)
        )

        print("\nCHECK 04: Transaction status reconciliation")

        for status, count in sorted(risk_counts.items()):
            print(f"{status}: {count:,}")

        print("RESULT: PASS")

    def test_05_risk_category_reconciliation(self):

        counts = self.risk[
            "risk_category"
        ].value_counts().to_dict()

        self.assertEqual(
            sum(counts.values()), len(self.cleaned)
        )

        self.assertTrue(
            set(counts).issubset(
                {"Low", "Medium", "High"}
            )
        )

        print("\nCHECK 05: Risk category reconciliation")

        for category in ["Low", "Medium", "High"]:
            print(f"{category}: {counts.get(category, 0):,}")

        print("RESULT: PASS")

    def test_06_transaction_amount_reconciliation(self):

        cleaned_amount = self.cleaned[
            "transaction_amount"
        ].sum()

        risk_amount = self.risk[
            "transaction_amount"
        ].sum()

        self.assertAlmostEqual(
            cleaned_amount, risk_amount, places=2
        )

        print("\nCHECK 06: Transaction amount reconciliation")
        print(f"Cleaned amount: INR {cleaned_amount:,.2f}")
        print(f"Dashboard source amount: INR {risk_amount:,.2f}")
        print("RESULT: PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
