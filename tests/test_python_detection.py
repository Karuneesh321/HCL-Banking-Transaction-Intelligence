"""Automated integration checks for Python detection outputs."""

import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / "data" / "cleaned"
REPORTS = ROOT / "data" / "reports"

RULE_SCORES = {
    "R01": 70,
    "R02": 40,
    "R03": 40,
    "R04": 80,
    "R05": 80,
    "R06": 90,
    "R07": 50,
}

EXPECTED_ALERTS = {
    "R01": 1,
    "R02": 1,
    "R03": 15,
    "R04": 1,
    "R05": 1,
    "R06": 1,
    "R07": 188,
}



if __package__:
    from .python_pipeline_fixture import build_workspace
else:
    from python_pipeline_fixture import build_workspace

class TestPythonDetection(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.fixture_root = build_workspace(cls.addClassCleanup, detection=True)

        cls.transactions = pd.read_csv(
            cls.fixture_root / "data" / "cleaned" / "Transactions.csv"
        )

        cls.accounts = pd.read_csv(
            cls.fixture_root / "data" / "cleaned" / "Accounts.csv"
        )

        cls.alerts = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "suspicious_activity_alerts.csv"
        )

        cls.risk = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "transaction_risk_scores.csv"
        )

        cls.suspicious = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "suspicious_transactions.csv"
        )

        cls.rule_summary = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "rule_detection_summary.csv"
        )

        cls.scenarios = pd.read_csv(
            cls.fixture_root / "data" / "reports" / "detection_test_results.csv"
        )

    def verify_scenario(self, rule, account, expected):

        matches = self.alerts[
            (self.alerts["rule_id"] == rule)
            & (self.alerts["account_id"] == account)
        ]

        self.assertEqual(len(matches), expected)

    def test_01_high_value_transaction(self):

        self.verify_scenario(
            "R01", "ACC000001", 1
        )

        matches = self.alerts[
            self.alerts["rule_id"] == "R01"
        ]

        self.assertTrue(
            (matches["transaction_amount"] >= 200000).all()
        )

        expected_ids = set(
            self.transactions.loc[
                self.transactions["transaction_amount"]
                >= 200000,
                "transaction_id"
            ]
        )

        self.assertEqual(
            set(matches["transaction_id"]),
            expected_ids
        )

    def test_02_rapid_transaction_detection(self):

        self.verify_scenario(
            "R02", "ACC000002", 1
        )

    def test_03_daily_transaction_frequency(self):

        self.verify_scenario(
            "R03", "ACC000003", 15
        )

        transactions = self.transactions.copy()

        transactions = transactions.sort_values([
            "account_id",
            "transaction_date",
            "transaction_time",
            "transaction_id"
        ])

        daily_count = transactions.groupby([
            "account_id",
            "transaction_date"
        ]).cumcount() + 1

        expected_ids = set(
            transactions.loc[
                daily_count > 10,
                "transaction_id"
            ]
        )

        actual_ids = set(
            self.alerts.loc[
                self.alerts["rule_id"] == "R03",
                "transaction_id"
            ]
        )

        self.assertEqual(actual_ids, expected_ids)

    def test_04_geographical_inconsistency(self):

        self.verify_scenario(
            "R04", "ACC000004", 1
        )

    def test_05_failures_followed_by_success(self):

        self.verify_scenario(
            "R05", "ACC000005", 1
        )

        matches = self.alerts[
            self.alerts["rule_id"] == "R05"
        ]

        self.assertTrue(
            matches["transaction_status"]
            .eq("Success").all()
        )

    def test_06_restricted_account_activity(self):

        self.verify_scenario(
            "R06", "ACC000006", 1
        )

        restricted = self.accounts.loc[
            self.accounts["account_status"].isin(
                ["Inactive", "Blocked"]
            ),
            "account_id"
        ]

        expected_ids = set(
            self.transactions.loc[
                self.transactions["account_id"]
                .isin(restricted),
                "transaction_id"
            ]
        )

        actual_ids = set(
            self.alerts.loc[
                self.alerts["rule_id"] == "R06",
                "transaction_id"
            ]
        )

        self.assertEqual(actual_ids, expected_ids)

    def test_07_historical_debit_detection(self):

        self.verify_scenario(
            "R07", "ACC000007", 1
        )

        matches = self.alerts[
            self.alerts["rule_id"] == "R07"
        ]

        self.assertTrue(
            matches["transaction_type"].eq("Debit").all()
        )

        self.assertTrue(
            matches["transaction_status"].eq("Success").all()
        )

    def test_08_total_rule_alert_count(self):

        self.assertEqual(len(self.alerts), 208)

        actual = self.alerts[
            "rule_id"
        ].value_counts().to_dict()

        self.assertEqual(actual, EXPECTED_ALERTS)

    def test_09_duplicate_alert_prevention(self):

        duplicates = self.alerts.duplicated(
            subset=["transaction_id", "rule_id"]
        )

        self.assertFalse(duplicates.any())

    def test_10_valid_transaction_references(self):

        self.assertTrue(
            self.alerts["transaction_id"].isin(
                self.transactions["transaction_id"]
            ).all()
        )

    def test_11_valid_account_references(self):

        self.assertTrue(
            self.alerts["account_id"].isin(
                self.accounts["account_id"]
            ).all()
        )

    def test_12_risk_score_boundaries(self):

        scores = self.risk["risk_score"]

        self.assertFalse(scores.isna().any())
        self.assertTrue(scores.between(0, 100).all())

    def test_13_risk_category_consistency(self):

        expected = self.risk["risk_score"].map(
            lambda score:
            "Low" if score < 30
            else "Medium" if score < 70
            else "High"
        )

        self.assertTrue(
            self.risk["risk_category"].eq(expected).all()
        )

    def test_14_risk_score_aggregation(self):

        alerts = self.alerts.drop_duplicates(
            subset=["transaction_id", "rule_id"]
        ).copy()

        alerts["expected_score"] = alerts[
            "rule_id"
        ].map(RULE_SCORES)

        self.assertFalse(
            alerts["expected_score"].isna().any()
        )

        expected = alerts.groupby(
            "transaction_id"
        )["expected_score"].sum().clip(upper=100)

        actual = self.risk.set_index(
            "transaction_id"
        )["risk_score"]

        expected = expected.reindex(
            actual.index, fill_value=0
        )

        self.assertTrue(actual.eq(expected).all())

    def test_15_transaction_level_record_counts(self):

        self.assertEqual(len(self.risk), 29561)

        self.assertEqual(
            set(self.risk["transaction_id"]),
            set(self.transactions["transaction_id"])
        )

    def test_16_unique_transaction_risk_records(self):

        self.assertTrue(
            self.risk["transaction_id"].is_unique
        )

    def test_17_suspicious_transaction_consistency(self):

        alert_ids = set(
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

        self.assertEqual(alert_ids, suspicious_ids)
        self.assertEqual(alert_ids, flagged_ids)

        self.assertTrue(
            self.suspicious["transaction_id"].is_unique
        )

    def test_18_unflagged_transaction_risk_scores(self):

        unflagged = self.risk[
            self.risk["is_suspicious"] == 0
        ]

        self.assertGreater(len(unflagged), 0)

        self.assertTrue(
            unflagged["risk_score"].eq(0).all()
        )

        self.assertTrue(
            unflagged["risk_category"].eq("Low").all()
        )

    def test_19_rule_summary_reconciliation(self):

        actual = self.rule_summary.set_index(
            "rule_id"
        )["alert_count"].to_dict()

        self.assertEqual(actual, EXPECTED_ALERTS)

        self.assertEqual(
            self.rule_summary["alert_count"].sum(),
            len(self.alerts)
        )

    def test_20_controlled_scenario_validation(self):

        self.assertEqual(len(self.scenarios), 7)

        for number in range(1, 8):

            rule = f"R{number:02d}"
            account = f"ACC{number:06d}"

            matches = self.alerts[
                (self.alerts["rule_id"] == rule)
                & (self.alerts["account_id"] == account)
            ]

            with self.subTest(rule=rule):
                self.assertGreater(len(matches), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
