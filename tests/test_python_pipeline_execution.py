"""End-to-end verification using controlled fresh CSV inputs."""

import csv
import unittest

import pandas as pd

if __package__:
    from .python_pipeline_fixture import (
        create_workspace, run_python
    )
else:
    from python_pipeline_fixture import (
        create_workspace, run_python
    )


class TestPipelineExecution(unittest.TestCase):

    def test_input_changes_detection_output(self):

        workspace = create_workspace(self.addCleanup)

        raw = workspace / "data" / "raw"
        raw.mkdir(parents=True)

        def write(name, columns, rows):
            with (raw / f"{name}.csv").open(
                "w", newline="", encoding="utf-8"
            ) as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows(rows)

        write(
            "Customers",
            [
                "customer_id", "customer_name", "email",
                "phone_number", "city", "state",
                "registration_date"
            ],
            [[
                "C001", "Test Customer", "test@example.com",
                "0000000001", "Bengaluru", "Karnataka",
                "2024-01-01"
            ]]
        )

        write(
            "Branches",
            [
                "branch_id", "branch_name", "city",
                "state", "branch_manager"
            ],
            [[
                "B001", "Test Branch", "Bengaluru",
                "Karnataka", "Test Manager"
            ]]
        )

        write(
            "Accounts",
            [
                "account_id", "customer_id", "branch_name",
                "branch_id", "account_type",
                "account_open_date", "account_status",
                "available_balance"
            ],
            [[
                "A001", "C001", "Test Branch", "B001",
                "Savings", "2025-01-01", "Active", "500000"
            ]]
        )

        columns = [
            "transaction_id", "account_id",
            "transaction_date", "transaction_time",
            "transaction_type", "transaction_amount",
            "transaction_mode", "merchant_name",
            "transaction_location", "transaction_status"
        ]

        def transaction(identifier, amount, account="A001"):
            return [
                identifier, account, "2026-11-01",
                "10:00:00", "Debit", amount, "UPI",
                "Test Merchant", "Bengaluru", "Success"
            ]

        rows = [
            transaction("T001", 1000),
            transaction("T002", 250000),
            transaction("T002", 250000),
            transaction("T003", 300000),
            transaction("T004", -500),
            transaction("T005", 500, "")
        ]

        write("Transactions", columns, rows)

        self.assertFalse(
            (workspace / "data" / "cleaned").exists()
        )

        run_python(workspace, "-m", "src.etl.pipeline")
        run_python(
            workspace, "-m", "src.detection.risk_scoring"
        )

        cleaned = pd.read_csv(
            workspace / "data/cleaned/Transactions.csv"
        )

        self.assertEqual(
            set(cleaned["transaction_id"]),
            {"T001", "T002", "T003"}
        )

        alerts_file = (
            workspace / "data/reports"
            / "suspicious_activity_alerts.csv"
        )

        alerts = pd.read_csv(alerts_file)

        self.assertEqual(
            set(alerts["transaction_id"]),
            {"T002", "T003"}
        )

        self.assertTrue(alerts["rule_id"].eq("R01").all())

        # Change both copies of T002.
        rows[1][5] = 1500
        rows[2][5] = 1500

        write("Transactions", columns, rows)

        # Also verify backwards-compatible script execution.
        run_python(workspace, "src/etl/pipeline.py")
        run_python(
            workspace, "src/detection/risk_scoring.py"
        )

        updated_alerts = pd.read_csv(alerts_file)

        self.assertEqual(
            set(updated_alerts["transaction_id"]),
            {"T003"}
        )

        risk = pd.read_csv(
            workspace / "data/reports"
            / "transaction_risk_scores.csv"
        ).set_index("transaction_id")

        self.assertEqual(risk.loc["T002", "risk_score"], 0)
        self.assertEqual(risk.loc["T003", "risk_score"], 70)

        print("\nFresh ETL execution: PASS")
        print("Fresh detection execution: PASS")
        print("Changed input changes detection: PASS")
        print("Module and direct script execution: PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
