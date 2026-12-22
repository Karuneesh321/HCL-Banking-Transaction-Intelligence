"""Alert review and R07 threshold sensitivity analysis."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "data" / "reports"

alerts = pd.read_csv(
    REPORTS / "suspicious_activity_alerts.csv"
)

transactions = pd.read_csv(
    ROOT / "data" / "cleaned" / "Transactions.csv"
)

risk = pd.read_csv(
    REPORTS / "transaction_risk_scores.csv"
)

print("=" * 65)
print("INC-07: FALSE-POSITIVE REVIEW AND SENSITIVITY ANALYSIS")
print("=" * 65)

print("\n1. BASELINE DETECTION RESULTS")
print("Total transactions:", len(transactions))
print("Total rule alerts:", len(alerts))
print("Unique suspicious transactions:",
      alerts["transaction_id"].nunique())

print("\n2. RULE-WISE ALERT DISTRIBUTION")

distribution = alerts["rule_id"].value_counts().sort_index()

for rule, count in distribution.items():

    percentage = count / len(alerts) * 100

    print(f"{rule}: {count} alerts ({percentage:.2f}%)")

print("\n3. R07 THRESHOLD SENSITIVITY ANALYSIS")

debits = transactions[
    (transactions["transaction_type"] == "Debit")
    & (transactions["transaction_status"] == "Success")
].copy()

debits = debits.sort_values([
    "account_id",
    "transaction_date",
    "transaction_time",
    "transaction_id"
])

grouped = debits.groupby("account_id")

debits["prior_count"] = grouped.cumcount()

debits["prior_sum"] = (
    grouped["transaction_amount"].cumsum()
    - debits["transaction_amount"]
)

debits["prior_average"] = (
    debits["prior_sum"]
    / debits["prior_count"].replace(0, float("nan"))
)

eligible = debits[
    debits["prior_count"] >= 10
].copy()

eligible["amount_ratio"] = (
    eligible["transaction_amount"]
    / eligible["prior_average"]
)

baseline_ids = set(
    alerts.loc[
        alerts["rule_id"] == "R07",
        "transaction_id"
    ]
)

baseline = eligible[
    eligible["amount_ratio"] > 5
]

assert set(baseline["transaction_id"]) == baseline_ids, (
    "R07 baseline does not match existing detection results"
)

print("Baseline R07 reproduction: PASS")

results = []

for threshold in [3, 5, 7, 10]:

    flagged = eligible[
        eligible["amount_ratio"] > threshold
    ]

    scenario_detected = flagged[
        "account_id"
    ].eq("ACC000007").any()

    reduction = (
        (len(baseline) - len(flagged))
        / len(baseline) * 100
    )

    results.append({
        "threshold_multiplier": threshold,
        "minimum_prior_debits": 10,
        "alert_count": len(flagged),
        "unique_accounts": flagged["account_id"].nunique(),
        "alert_reduction_vs_baseline_pct": round(reduction, 2),
        "controlled_scenario_detected": bool(scenario_detected)
    })

sensitivity = pd.DataFrame(results)

print(sensitivity.to_string(index=False))

print("\n4. POTENTIAL FALSE-POSITIVE REVIEW")

review = alerts.merge(
    risk[["transaction_id", "risk_score"]],
    on="transaction_id",
    how="left",
    validate="many_to_one"
)

review["review_status"] = "Pending Manual Review"

review["review_reason"] = review["rule_id"].map({
    "R01": "Verify legitimate high-value payment",
    "R02": "Verify repeated purchases or payment retries",
    "R03": "Verify normal high-frequency account activity",
    "R04": "Verify remote payment or location accuracy",
    "R05": "Verify legitimate authentication retries",
    "R06": "Verify account status and transaction timing",
    "R07": "Verify legitimate unusual purchase or transfer"
})

review["fraud_confirmation"] = "Unknown"

review.to_csv(
    REPORTS / "false_positive_review.csv",
    index=False
)

sensitivity.to_csv(
    REPORTS / "r07_threshold_sensitivity.csv",
    index=False
)

print("Alert records prepared for review:", len(review))
print("Confirmed false positives: Not established")
print("Confirmed fraud cases: Not established")

print("\n5. INVESTIGATION CONCLUSION")
print("Suspicious alerts require manual investigation.")
print("Higher thresholds may reduce alert volume.")
print("Reduced alert volume does not prove improved accuracy.")
print("The original R07 threshold remains unchanged at 5x.")
print("No fraud ground-truth labels are available.")

print("\nRESULT: FALSE-POSITIVE REVIEW COMPLETED")
