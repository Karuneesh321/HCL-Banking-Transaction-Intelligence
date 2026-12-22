
from pathlib import Path
from math import radians, sin, cos, sqrt, asin
from collections import deque

import pandas as pd


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[2]
CLEANED_DIR = ROOT / "data" / "cleaned"

HIGH_VALUE_THRESHOLD = 200000

RAPID_TRANSACTION_COUNT = 5
RAPID_TRANSACTION_MINUTES = 10

DAILY_TRANSACTION_LIMIT = 10

DISTANCE_THRESHOLD_KM = 300
LOCATION_TIME_LIMIT_MINUTES = 30

FAILED_TRANSACTION_LIMIT = 3
FAILED_TIME_LIMIT_MINUTES = 30

UNUSUAL_DEBIT_MULTIPLIER = 5
MINIMUM_DEBIT_HISTORY = 10


# ==================================================
# CITY COORDINATES
# ==================================================

CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Chennai": (13.0827, 80.2707),
    "Hyderabad": (17.3850, 78.4867),
    "Kolkata": (22.5726, 88.3639),
    "Pune": (18.5204, 73.8567),
    "Ahmedabad": (23.0225, 72.5714),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Surat": (21.1702, 72.8311),
    "Nagpur": (21.1458, 79.0882),
    "Patna": (25.5941, 85.1376),
    "Kochi": (9.9312, 76.2673),
    "Mysuru": (12.2958, 76.6394),
    "Mangaluru": (12.9141, 74.8560),
    "Belagavi": (15.8497, 74.4977),
    "Hubballi": (15.3647, 75.1240),
    "Coimbatore": (11.0168, 76.9558),
    "Thiruvananthapuram": (8.5241, 76.9366)
}


RULE_CONFIG = {
    "R01": {
        "name": "High-value transaction",
        "risk": "High"
    },
    "R02": {
        "name": "Rapid transactions",
        "risk": "Medium"
    },
    "R03": {
        "name": "Excessive daily transactions",
        "risk": "Medium"
    },
    "R04": {
        "name": "Geographical anomaly",
        "risk": "High"
    },
    "R05": {
        "name": "Repeated failures followed by success",
        "risk": "High"
    },
    "R06": {
        "name": "Account status violation",
        "risk": "High"
    },
    "R07": {
        "name": "Unusual debit amount",
        "risk": "Medium"
    }
}


ALERT_COLUMNS = [
    "transaction_id",
    "account_id",
    "transaction_date",
    "transaction_time",
    "transaction_amount",
    "transaction_type",
    "transaction_mode",
    "transaction_location",
    "transaction_status",
    "rule_id",
    "rule_name",
    "risk_category",
    "reason"
]


# ==================================================
# LOAD CLEANED DATA
# ==================================================

def load_detection_data():

    transactions = pd.read_csv(
        CLEANED_DIR / "Transactions.csv"
    )

    accounts = pd.read_csv(
        CLEANED_DIR / "Accounts.csv"
    )

    transactions["transaction_amount"] = (
        pd.to_numeric(
            transactions["transaction_amount"],
            errors="raise"
        )
    )

    transactions["timestamp"] = pd.to_datetime(
        transactions["transaction_date"].astype(str)
        + " "
        + transactions["transaction_time"].astype(str),
        format="%Y-%m-%d %H:%M:%S",
        errors="raise"
    )

    transactions = transactions.sort_values(
        ["account_id", "timestamp", "transaction_id"]
    ).reset_index(drop=True)

    return transactions, accounts


# ==================================================
# CREATE ALERT
# ==================================================

def create_alert(row, rule_id, reason):

    return {
        "transaction_id": row["transaction_id"],
        "account_id": row["account_id"],
        "transaction_date": row["transaction_date"],
        "transaction_time": row["transaction_time"],
        "transaction_amount": row["transaction_amount"],
        "transaction_type": row["transaction_type"],
        "transaction_mode": row["transaction_mode"],
        "transaction_location": row["transaction_location"],
        "transaction_status": row["transaction_status"],
        "rule_id": rule_id,
        "rule_name": RULE_CONFIG[rule_id]["name"],
        "risk_category": RULE_CONFIG[rule_id]["risk"],
        "reason": reason
    }


# ==================================================
# R01: HIGH-VALUE TRANSACTIONS
# ==================================================

def detect_r01(transactions):

    alerts = []

    flagged = transactions[
        transactions["transaction_amount"]
        >= HIGH_VALUE_THRESHOLD
    ]

    for _, row in flagged.iterrows():

        alerts.append(
            create_alert(
                row,
                "R01",
                f"Transaction amount INR "
                f"{row['transaction_amount']:,.2f} "
                f"meets or exceeds threshold INR "
                f"{HIGH_VALUE_THRESHOLD:,.2f}"
            )
        )

    return alerts


# ==================================================
# R02: RAPID TRANSACTIONS
# ==================================================

def detect_r02(transactions):

    alerts = []

    window = pd.Timedelta(
        minutes=RAPID_TRANSACTION_MINUTES
    )

    for _, group in transactions.groupby("account_id"):

        recent = deque()

        for _, row in group.iterrows():

            current_time = row["timestamp"]

            while (
                recent
                and current_time - recent[0] > window
            ):
                recent.popleft()

            recent.append(current_time)

            if len(recent) >= RAPID_TRANSACTION_COUNT:

                alerts.append(
                    create_alert(
                        row,
                        "R02",
                        f"{len(recent)} transactions "
                        f"within "
                        f"{RAPID_TRANSACTION_MINUTES} minutes"
                    )
                )

    return alerts


# ==================================================
# R03: EXCESSIVE DAILY TRANSACTIONS
# ==================================================

def detect_r03(transactions):

    alerts = []

    daily_counts = transactions.groupby(
        ["account_id", "transaction_date"]
    ).cumcount() + 1

    flagged = transactions[
        daily_counts > DAILY_TRANSACTION_LIMIT
    ]

    for index, row in flagged.iterrows():

        alerts.append(
            create_alert(
                row,
                "R03",
                f"Transaction number "
                f"{daily_counts.loc[index]} for the day "
                f"exceeds daily limit "
                f"{DAILY_TRANSACTION_LIMIT}"
            )
        )

    return alerts


# ==================================================
# HAVERSINE DISTANCE CALCULATION
# ==================================================

def calculate_distance(city1, city2):

    if (
        city1 not in CITY_COORDINATES
        or city2 not in CITY_COORDINATES
    ):
        return None

    lat1, lon1 = CITY_COORDINATES[city1]
    lat2, lon2 = CITY_COORDINATES[city2]

    lat1, lon1, lat2, lon2 = map(
        radians,
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1)
        * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * asin(
        sqrt(min(1.0, a))
    )


# ==================================================
# R04: GEOGRAPHICAL ANOMALY
# ==================================================

def detect_r04(transactions):

    alerts = []

    window = pd.Timedelta(
        minutes=LOCATION_TIME_LIMIT_MINUTES
    )

    for _, group in transactions.groupby("account_id"):

        recent = deque()

        for _, row in group.iterrows():

            current_time = row["timestamp"]

            while (
                recent
                and current_time
                - recent[0]["timestamp"] > window
            ):
                recent.popleft()

            for previous in reversed(recent):

                previous_city = previous[
                    "transaction_location"
                ]

                current_city = row[
                    "transaction_location"
                ]

                if previous_city == current_city:
                    continue

                distance = calculate_distance(
                    previous_city,
                    current_city
                )

                minutes = (
                    current_time
                    - previous["timestamp"]
                ).total_seconds() / 60

                if (
                    distance is not None
                    and distance >= DISTANCE_THRESHOLD_KM
                ):

                    alerts.append(
                        create_alert(
                            row,
                            "R04",
                            f"Transactions in "
                            f"{previous_city} and "
                            f"{current_city}, approximately "
                            f"{distance:.1f} km apart, "
                            f"within {minutes:.1f} minutes"
                        )
                    )

                    break

            recent.append(row)

    return alerts


# ==================================================
# R05: REPEATED FAILURES THEN SUCCESS
# ==================================================

def detect_r05(transactions):

    alerts = []

    window = pd.Timedelta(
        minutes=FAILED_TIME_LIMIT_MINUTES
    )

    for _, group in transactions.groupby("account_id"):

        failures = deque()

        for _, row in group.iterrows():

            current_time = row["timestamp"]

            while (
                failures
                and current_time - failures[0] > window
            ):
                failures.popleft()

            status = str(
                row["transaction_status"]
            ).lower()

            if status == "failed":

                failures.append(current_time)

            elif status == "success":

                if len(failures) >= FAILED_TRANSACTION_LIMIT:

                    alerts.append(
                        create_alert(
                            row,
                            "R05",
                            f"Successful transaction after "
                            f"{len(failures)} consecutive "
                            f"failed transactions within "
                            f"{FAILED_TIME_LIMIT_MINUTES} minutes"
                        )
                    )

                failures.clear()

            else:

                failures.clear()

    return alerts


# ==================================================
# R06: INACTIVE OR BLOCKED ACCOUNT
# ==================================================

def detect_r06(transactions, accounts):

    alerts = []

    account_status = (
        accounts.set_index("account_id")[
            "account_status"
        ].to_dict()
    )

    for _, row in transactions.iterrows():

        status = account_status.get(
            row["account_id"], ""
        )

        if str(status).lower() in [
            "inactive", "blocked"
        ]:

            alerts.append(
                create_alert(
                    row,
                    "R06",
                    f"Transaction recorded for "
                    f"{status.lower()} account"
                )
            )

    return alerts


# ==================================================
# R07: UNUSUAL DEBIT AMOUNT
# ==================================================

def detect_r07(transactions):

    alerts = []

    debits = transactions[
        transactions["transaction_type"]
        .str.lower().eq("debit")
        &
        transactions["transaction_status"]
        .str.lower().eq("success")
    ]

    for _, group in debits.groupby("account_id"):

        historical_total = 0.0
        historical_count = 0

        for _, row in group.iterrows():

            amount = float(
                row["transaction_amount"]
            )

            if historical_count >= MINIMUM_DEBIT_HISTORY:

                average = (
                    historical_total
                    / historical_count
                )

                threshold = (
                    average
                    * UNUSUAL_DEBIT_MULTIPLIER
                )

                if average > 0 and amount > threshold:

                    alerts.append(
                        create_alert(
                            row,
                            "R07",
                            f"Debit INR {amount:,.2f} "
                            f"is {amount / average:.2f} times "
                            f"the historical average "
                            f"INR {average:,.2f}, based on "
                            f"{historical_count} previous debits"
                        )
                    )

            # Update history only after evaluation.
            historical_total += amount
            historical_count += 1

    return alerts


# ==================================================
# EXECUTE ALL DETECTION RULES
# ==================================================

def run_detection_rules(transactions, accounts):

    all_alerts = []

    rule_functions = {
        "R01": lambda: detect_r01(transactions),
        "R02": lambda: detect_r02(transactions),
        "R03": lambda: detect_r03(transactions),
        "R04": lambda: detect_r04(transactions),
        "R05": lambda: detect_r05(transactions),
        "R06": lambda: detect_r06(
            transactions, accounts
        ),
        "R07": lambda: detect_r07(transactions)
    }

    print("\n" + "=" * 65)
    print("SUSPICIOUS ACTIVITY DETECTION ENGINE")
    print("=" * 65)

    for rule_id, function in rule_functions.items():

        alerts = function()

        all_alerts.extend(alerts)

        print(
            f"{rule_id} | "
            f"{RULE_CONFIG[rule_id]['name']:<38}"
            f" | Alerts: {len(alerts):,}"
        )

    alerts_df = pd.DataFrame(
        all_alerts,
        columns=ALERT_COLUMNS
    )

    alerts_df = alerts_df.drop_duplicates(
        subset=["transaction_id", "rule_id"]
    )

    return alerts_df.reset_index(drop=True)


# ==================================================
# STANDALONE TEST
# ==================================================

if __name__ == "__main__":

    transactions, accounts = load_detection_data()

    print(
        f"Transactions loaded: "
        f"{len(transactions):,}"
    )

    print(
        f"Accounts loaded: "
        f"{len(accounts):,}"
    )

    alerts = run_detection_rules(
        transactions, accounts
    )

    print("-" * 65)

    print(
        f"Total rule alerts: "
        f"{len(alerts):,}"
    )

    print(
        f"Unique suspicious transactions: "
        f"{alerts['transaction_id'].nunique():,}"
    )

    print(
        f"Unique suspicious accounts: "
        f"{alerts['account_id'].nunique():,}"
    )

    print("\nInjected scenario verification:")

    for number in range(1, 8):

        account_id = f"ACC{number:06d}"
        rule_id = f"R{number:02d}"

        matched = alerts[
            alerts["account_id"].eq(account_id)
            & alerts["rule_id"].eq(rule_id)
        ]

        result = (
            "PASS" if not matched.empty else "FAIL"
        )

        print(
            f"{rule_id} | {account_id} | "
            f"{result} | Matches: {len(matched)}"
        )

    print("\nDetection engine execution completed.")

    print(
        "Alerts indicate suspicious activity, "
        "not confirmed fraud."
    )
