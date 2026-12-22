
from pathlib import Path
from datetime import datetime
import time

import pandas as pd

if __package__:
    from .detection_rules import (
        load_detection_data,
        run_detection_rules,
        RULE_CONFIG
    )
else:
    from detection_rules import (
        load_detection_data,
        run_detection_rules,
        RULE_CONFIG
    )


# ==================================================
# CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

REPORTS_DIR = ROOT / "data" / "reports"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)


RULE_SCORES = {
    "R01": 70,
    "R02": 40,
    "R03": 40,
    "R04": 80,
    "R05": 80,
    "R06": 90,
    "R07": 50
}


# ==================================================
# RISK CLASSIFICATION
# ==================================================

def classify_risk(score):

    if score >= 70:
        return "High"

    elif score >= 30:
        return "Medium"

    return "Low"


# ==================================================
# CALCULATE TRANSACTION RISK SCORES
# ==================================================

def calculate_risk_scores(transactions, alerts):

    alerts = alerts.copy()

    alerts = alerts.drop_duplicates(
        subset=["transaction_id", "rule_id"]
    )

    alerts["rule_score"] = alerts["rule_id"].map(
        RULE_SCORES
    )

    if alerts["rule_score"].isna().any():

        raise ValueError(
            "Unknown detection rule encountered"
        )

    aggregated = alerts.groupby(
        "transaction_id"
    ).agg(

        triggered_rules=(
            "rule_id",
            lambda values: ", ".join(
                sorted(set(values))
            )
        ),

        rule_count=(
            "rule_id",
            "nunique"
        ),

        risk_score=(
            "rule_score",
            "sum"
        ),

        reason=(
            "reason",
            lambda values: " | ".join(values)
        )

    ).reset_index()

    # Cap cumulative score at 100.
    aggregated["risk_score"] = (
        aggregated["risk_score"].clip(upper=100)
    )

    scored = transactions.merge(
        aggregated,
        on="transaction_id",
        how="left",
        validate="one_to_one"
    )

    scored["risk_score"] = (
        scored["risk_score"]
        .fillna(0)
        .astype(int)
    )

    scored["rule_count"] = (
        scored["rule_count"]
        .fillna(0)
        .astype(int)
    )

    scored["triggered_rules"] = (
        scored["triggered_rules"].fillna("")
    )

    scored["reason"] = scored["reason"].fillna(
        "No detection rules triggered"
    )

    scored["risk_category"] = (
        scored["risk_score"].apply(classify_risk)
    )

    scored["is_suspicious"] = (
        scored["rule_count"] > 0
    ).astype(int)

    scored["investigation_status"] = (
        scored["is_suspicious"].map({
            1: "Pending Review",
            0: "Not Flagged"
        })
    )

    scored = scored.drop(
        columns=["timestamp"],
        errors="ignore"
    )

    scored = scored.sort_values(
        ["risk_score", "transaction_id"],
        ascending=[False, True]
    ).reset_index(drop=True)

    return scored, alerts


# ==================================================
# SUSPICIOUS TRANSACTION REPORT
# ==================================================

def create_suspicious_report(scored):

    suspicious = scored[
        scored["is_suspicious"].eq(1)
    ].copy()

    return suspicious.reset_index(drop=True)


# ==================================================
# ACCOUNT-LEVEL RISK SUMMARY
# ==================================================

def create_account_summary(scored, accounts):

    summary = scored.groupby(
        "account_id"
    ).agg(

        total_transactions=(
            "transaction_id",
            "count"
        ),

        suspicious_transactions=(
            "is_suspicious",
            "sum"
        ),

        maximum_risk_score=(
            "risk_score",
            "max"
        ),

        total_transaction_amount=(
            "transaction_amount",
            "sum"
        )

    ).reset_index()

    suspicious_amounts = scored[
        scored["is_suspicious"].eq(1)
    ].groupby(
        "account_id"
    )["transaction_amount"].sum()

    summary["suspicious_transaction_amount"] = (
        summary["account_id"]
        .map(suspicious_amounts)
        .fillna(0)
    )

    summary["suspicious_percentage"] = (
        summary["suspicious_transactions"]
        / summary["total_transactions"]
        * 100
    ).round(2)

    summary["account_risk_category"] = (
        summary["maximum_risk_score"]
        .apply(classify_risk)
    )

    summary = summary.merge(

        accounts[[
            "account_id",
            "customer_id",
            "branch_id",
            "branch_name",
            "account_type",
            "account_status"
        ]],

        on="account_id",
        how="left",
        validate="one_to_one"
    )

    summary = summary.sort_values(

        [
            "maximum_risk_score",
            "suspicious_transactions"
        ],

        ascending=[False, False]

    ).reset_index(drop=True)

    return summary


# ==================================================
# RULE-WISE SUMMARY
# ==================================================

def create_rule_summary(alerts):

    records = []

    for rule_id, config in RULE_CONFIG.items():

        matched = alerts[
            alerts["rule_id"].eq(rule_id)
        ]

        records.append({

            "rule_id": rule_id,

            "rule_name": config["name"],

            "base_risk_category": config["risk"],

            "rule_score": RULE_SCORES[rule_id],

            "alert_count": len(matched),

            "unique_transactions":
                matched["transaction_id"].nunique(),

            "unique_accounts":
                matched["account_id"].nunique(),

            "flagged_transaction_amount":
                matched["transaction_amount"].sum()

        })

    return pd.DataFrame(records)


# ==================================================
# SCENARIO VALIDATION
# ==================================================

def validate_injected_scenarios(alerts):

    results = []

    for number in range(1, 8):

        account_id = f"ACC{number:06d}"
        rule_id = f"R{number:02d}"

        matched = alerts[

            alerts["account_id"].eq(account_id)

            &

            alerts["rule_id"].eq(rule_id)

        ]

        results.append({

            "rule_id": rule_id,

            "account_id": account_id,

            "scenario": RULE_CONFIG[rule_id]["name"],

            "matched_alerts": len(matched),

            "test_result":
                "PASS" if len(matched) > 0 else "FAIL"

        })

    return pd.DataFrame(results)


# ==================================================
# EXPORT REPORTS
# ==================================================

def export_report(df, filename):

    destination = REPORTS_DIR / filename

    temporary = destination.with_suffix(".csv.tmp")

    df.to_csv(
        temporary,
        index=False,
        encoding="utf-8",
        float_format="%.2f"
    )

    temporary.replace(destination)

    print(
        f"Exported: {filename} "
        f"| {len(df):,} records"
    )


# ==================================================
# MAIN DETECTION AND RISK PIPELINE
# ==================================================

def run_risk_pipeline():

    start_time = time.perf_counter()

    transactions, accounts = load_detection_data()

    alerts = run_detection_rules(
        transactions,
        accounts
    )

    scored, alerts = calculate_risk_scores(
        transactions,
        alerts
    )

    suspicious = create_suspicious_report(
        scored
    )

    account_summary = create_account_summary(
        scored,
        accounts
    )

    rule_summary = create_rule_summary(
        alerts
    )

    scenario_results = validate_injected_scenarios(
        alerts
    )

    # Validate report consistency.
    assert len(scored) == len(transactions)

    assert scored["transaction_id"].is_unique

    assert scored["risk_score"].between(
        0, 100
    ).all()

    assert len(suspicious) == (
        alerts["transaction_id"].nunique()
    )

    assert len(suspicious) == (
        scored["is_suspicious"].sum()
    )

    assert set(alerts["transaction_id"]).issubset(
        set(scored["transaction_id"])
    )

    # Export all reports.
    print("\n" + "=" * 65)
    print("EXPORTING DETECTION REPORTS")
    print("=" * 65)

    export_report(
        alerts,
        "suspicious_activity_alerts.csv"
    )

    export_report(
        scored,
        "transaction_risk_scores.csv"
    )

    export_report(
        suspicious,
        "suspicious_transactions.csv"
    )

    export_report(
        account_summary,
        "account_risk_summary.csv"
    )

    export_report(
        rule_summary,
        "rule_detection_summary.csv"
    )

    export_report(
        scenario_results,
        "detection_test_results.csv"
    )

    # Calculate final statistics.
    total_transactions = len(scored)

    total_suspicious = len(suspicious)

    total_normal = (
        total_transactions - total_suspicious
    )

    high_risk = int(
        scored["risk_category"].eq("High").sum()
    )

    medium_risk = int(
        scored["risk_category"].eq("Medium").sum()
    )

    low_risk = int(
        scored["risk_category"].eq("Low").sum()
    )

    suspicious_percentage = (

        total_suspicious / total_transactions * 100

        if total_transactions else 0

    )

    passed = int(
        scenario_results["test_result"]
        .eq("PASS").sum()
    )

    elapsed = time.perf_counter() - start_time

    summary = (

        "SUSPICIOUS ACTIVITY DETECTION SUMMARY\n"

        + "=" * 55 + "\n"

        + f"Execution date: {datetime.now()}\n"

        + f"Total transactions: {total_transactions:,}\n"

        + f"Total rule alerts: {len(alerts):,}\n"

        + f"Suspicious transactions: {total_suspicious:,}\n"

        + f"Non-flagged transactions: {total_normal:,}\n"

        + f"Suspicious accounts: "
        + f"{suspicious['account_id'].nunique():,}\n"

        + f"High risk: {high_risk:,}\n"

        + f"Medium risk: {medium_risk:,}\n"

        + f"Low risk: {low_risk:,}\n"

        + f"Suspicious percentage: "
        + f"{suspicious_percentage:.2f}%\n"

        + f"Injected scenarios passed: {passed}/7\n"

        + f"Execution time: {elapsed:.2f} seconds\n"

        + "=" * 55 + "\n"

        + "Alerts indicate suspicious activity, "
        + "not confirmed fraud.\n"

    )

    summary_path = (
        REPORTS_DIR / "detection_execution_summary.txt"
    )

    summary_path.write_text(
        summary,
        encoding="utf-8"
    )

    print("\n" + summary)

    print("\nRULE-WISE DETECTION SUMMARY")

    print(
        rule_summary.to_string(index=False)
    )

    print("\nINJECTED SCENARIO TEST RESULTS")

    print(
        scenario_results.to_string(index=False)
    )

    if passed == 7:

        print(
            "\nAll seven injected scenarios passed."
        )

    else:

        print(
            "\nWARNING: Some injected scenarios failed."
        )

    print(
        f"\nReports saved to: {REPORTS_DIR}"
    )

    return scored, suspicious, alerts


if __name__ == "__main__":

    run_risk_pipeline()
