"""Isolated ETL failure and restart recovery test."""

import sys
import shutil
import tempfile
import subprocess
import unittest
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


class TestPythonRecovery(unittest.TestCase):

    def test_01_etl_failure_and_recovery(self):

        with tempfile.TemporaryDirectory(
            prefix="banking_etl_recovery_"
        ) as directory:

            sandbox = Path(directory)

            shutil.copytree(
                ROOT / "src" / "etl",
                sandbox / "src" / "etl"
            )

            shutil.copytree(
                ROOT / "data" / "raw",
                sandbox / "data" / "raw"
            )

            (sandbox / "data" / "cleaned").mkdir(
                parents=True, exist_ok=True
            )

            (sandbox / "data" / "reports").mkdir(
                parents=True, exist_ok=True
            )

            pipeline = (
                sandbox / "src" / "etl" / "pipeline.py"
            )

            transaction_file = (
                sandbox / "data" / "raw"
                / "Transactions.csv"
            )

            backup_file = (
                transaction_file.with_suffix(".backup")
            )

            print("\n=== INC-05: ETL FAILURE AND RECOVERY ===")

            print("\nSTEP 1: Isolated test environment created")

            transaction_file.rename(backup_file)

            print("\nSTEP 2: Simulated missing input file")
            print("Missing file: Transactions.csv")

            failed_run = subprocess.run(
                [sys.executable, str(pipeline)],
                cwd=sandbox,
                capture_output=True,
                text=True
            )

            print("\nSTEP 3: Failure detection")
            print("Exit code:", failed_run.returncode)

            self.assertNotEqual(
                failed_run.returncode, 0,
                "Pipeline did not signal failure"
            )

            self.assertIn(
                "Transactions.csv",
                failed_run.stdout + failed_run.stderr
            )

            self.assertFalse(
                (sandbox / "data" / "cleaned"
                 / "Transactions.csv").exists()
            )

            print("Failure detected: PASS")
            print("No cleaned transaction file created: PASS")

            backup_file.rename(transaction_file)

            print("\nSTEP 4: Missing file restored")

            recovered_run = subprocess.run(
                [sys.executable, str(pipeline)],
                cwd=sandbox,
                capture_output=True,
                text=True
            )

            print("\nSTEP 5: Restarting ETL pipeline")
            print("Exit code:", recovered_run.returncode)

            self.assertEqual(
                recovered_run.returncode,
                0,
                recovered_run.stdout + recovered_run.stderr
            )

            print("Pipeline restart: PASS")

            print("\nSTEP 6: Recovered output validation")

            expected_counts = {
                "Customers": 1000,
                "Branches": 20,
                "Accounts": 1190,
                "Transactions": 29561,
            }

            primary_keys = {
                "Customers": "customer_id",
                "Branches": "branch_id",
                "Accounts": "account_id",
                "Transactions": "transaction_id",
            }

            for name, expected in expected_counts.items():

                path = (
                    sandbox / "data" / "cleaned"
                    / f"{name}.csv"
                )

                self.assertTrue(path.is_file())

                df = pd.read_csv(path, dtype=str)

                self.assertEqual(len(df), expected)

                self.assertTrue(
                    df[primary_keys[name]].is_unique
                )

                original = (
                    ROOT / "data" / "cleaned"
                    / f"{name}.csv"
                )

                self.assertEqual(
                    path.read_bytes(),
                    original.read_bytes()
                )

                print(f"{name}: {len(df):,} records - PASS")

            summary = pd.read_csv(
                sandbox / "data" / "reports"
                / "processing_summary.csv"
            )

            self.assertEqual(
                summary["raw_records"].sum(), 32220
            )

            self.assertEqual(
                summary["valid_records"].sum(), 31771
            )

            self.assertEqual(
                summary["rejected_records"].sum(), 449
            )

            print("\nSTEP 7: Recovery reconciliation")
            print("Raw records: 32,220")
            print("Valid records: 31,771")
            print("Rejected records: 449")
            print("Duplicate primary keys: 0")
            print("Recovered datasets match baseline: PASS")
            print("Original datasets untouched: PASS")
            print("\nRESULT: ETL FAILURE AND RECOVERY PASSED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
