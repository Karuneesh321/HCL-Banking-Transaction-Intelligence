# Banking Transaction Intelligence — SQL Investigation and Business Analysis

## Project and module overview

This module supplies read-only MySQL queries for business investigation, suspicious activity review, and data validation. It operates on the four relational banking tables created by the repository DDL. The ETL provides cleaned records for loading; Python detection is implemented in `src/detection/detection_rules.py`, with score aggregation in `src/detection/risk_scoring.py`. Alerts support analyst review and do not establish confirmed fraud.

## Database schema and runtime assumptions

The database is `banking_transaction_system` and contains:

| Table | Key fields and relationships |
|---|---|
| `Customers` | `customer_id` primary key; name and contact/location attributes. |
| `Branches` | `branch_id` primary key; branch name and location. |
| `Accounts` | `account_id` primary key; required customer FK; nullable branch FK; account type, open date, status and balance. |
| `Transactions` | `transaction_id` primary key; required account FK; date, time, type, amount, mode, merchant, location and status. |

Amounts use `DECIMAL(15,2)`. Transaction date and time are separate `DATE` and `TIME` values; time comparisons combine them with `TIMESTAMP(date,time)`. The DDL does not declare a server version. `sql/04_investigation_queries.sql` uses CTEs and window functions, so it requires MySQL 8.0+. MySQL 8.0.16+ is recommended because earlier 8.0 releases parsed but did not enforce CHECK constraints.

The exact query execution order and definitions are in `sql/04_investigation_queries.sql`; integrity and metadata checks are in `sql/05_validation_queries.sql`.

## Business investigation queries

The 15 numbered queries cover:

1. Counts of customers, branches, accounts and transactions.
2. Account mix by type.
3. Account mix by status.
4. Transaction type counts and attempted amounts.
5. Channel/mode counts and attempted amounts.
6. Status counts and amounts, distinguishing successful from failed/pending activity.
7. Daily attempt volume, attempted value and successful value.
8. Monthly attempt and successful value trends.
9. Top customers by attempted transaction value, with successful value alongside it.
10. Top accounts by transaction count and attempted value.
11. R01 high-value transaction detail.
12. Failed and pending attempts by status, type and mode.
13. Branch activity, retaining unassigned branch accounts and zero activity counts.
14. Customer account and transaction summary, including customers without accounts.
15. Rule-level suspicious activity summary, unique transactions and affected accounts.

Attempted value includes all recorded statuses. Successful value is explicitly filtered to `Success`; neither label should be confused with a different settlement or accounting measure. LEFT JOINs retain customers/accounts with no activity where that is useful. Count fields use `COUNT` or `COALESCE` to return zero where the join otherwise produces no match.

## Detection rules and Python parity

The thresholds below were checked against the constants and functions in `src/detection/detection_rules.py`. That code constructs a combined timestamp, sorts by account, timestamp and transaction ID, and processes chronological rules. Rule alerts are deduplicated by `(transaction_id, rule_id)`. Risk scoring in `risk_scoring.py` sums distinct triggered rule scores and caps each transaction score at 100; the SQL summary here reports alerts, not risk scores.

| Rule | Exact Python behavior | SQL implementation |
|---|---|---|
| R01 | Amount `>= 200000`, all transaction types/statuses. It does not require a timestamp. | Direct scan of `Transactions`, including NULL timestamp rows. |
| R02 | Per account, rolling 10-minute deque. Expire only entries more than 10 minutes old; append current attempt, then alert the fifth and every later attempt while count remains at least five. All statuses count. | Correlated timestamp window includes current row and inclusive lower bound. Transaction ID breaks timestamp ties and preserves Python ordering. |
| R03 | Per account and transaction date, `cumcount()+1`; alert only positions greater than 10 (the 11th and later), not every row in an over-limit day. All statuses count. | `ROW_NUMBER` with time and transaction ID ordering, then `daily_n > 10`. Rows with NULL dates do not form a pandas group and are not flagged. |
| R04 | Compare current attempt with earlier attempts in the prior 30 minutes, skip same-city pairs, use the hard-coded city-center Haversine distances, and alert current row at distance `>= 300 km`. Unknown cities have no distance. | Exact 20-city Python mapping embedded in a CTE, same Earth radius (6371 km), Haversine/clamp and threshold. Prior-row ordering includes timestamp ties resolved by transaction ID. Unknown locations are skipped. |
| R05 | A success alerts when at least three consecutive failures remain in the preceding 30 minutes. Failures older than 30 minutes expire. Success emits (if qualified) then clears; pending and any other non-failed/non-success status clear the run. | The three immediately preceding sorted rows must be failed and the oldest must be within 30 minutes. This is sufficient for the qualifying predicate even if the queue held more than three failures. Pending or other rows naturally break the consecutive run. |
| R06 | Alert every transaction whose account's loaded status, case-insensitively, is Inactive or Blocked. | Join transactions to accounts and compare lowercased status. |
| R07 | For each account's successful debits only, test current amount strictly `> 5 * average` when at least 10 earlier successful debits exist; only after evaluation is current amount added to history. | Window count and average end at `1 PRECEDING`; successful debit filter is applied inside each aggregate. Uses strict `>` and positive average. |

For R02/R04/R05/R07, valid timestamp values are required by Python's `load_detection_data()` parsing. The SQL chronological CTE likewise uses rows with non-NULL date and time. R01 is outside that CTE so a NULL time does not silently remove a high-value alert. If malformed non-NULL date/time values exist in a manually loaded database, they cannot be represented as the parsed Python timestamps and must be corrected/validated before parity comparison.

The R04 mapping is maintainable without altering the database: it is a clearly isolated CTE copied from `CITY_COORDINATES`. That avoids schema changes and does not fabricate values for unmapped locations. When the Python mapping changes, update the SQL CTE before claiming parity.

## Validation strategy

The validation script checks the expected cleaned counts (1,000 customers, 20 branches, 1,190 accounts, 29,561 transactions), primary-key null/duplicate conditions, customer/branch/account foreign-key relationships, account and transaction categories, important required fields, column definitions and declared indexes/keys. Summary checks report `PASS` or `FAIL`; category/NULL result counts identify the failing area. A NULL `Accounts.branch_id` is permitted and excluded from orphan branch failures. DDL foreign keys and PKs provide structural enforcement, while the validation checks also identify damage from imports or constraint-bypassing operations.

## Testing status and results

No MySQL or MariaDB command-line client is available in the current environment, and no connected populated database session was available. SQL execution, syntax validation against a live server, row outputs, rule counts, and SQL-to-Python alert-pair reconciliation are therefore **PENDING**. No SQL result counts are claimed here.

The existing `docs/python_testing_documentation.md` reports 20/20 Python detection tests and 51/51 total Python tests in its recorded run. Those are existing project documentation results; they do not constitute SQL execution or parity testing, and were not rerun as part of this SQL review.

## Execution instructions

1. Use MySQL 8.0+ (preferably 8.0.16+) and select the `banking_transaction_system` database.
2. Create the schema with `sql/01_create_database.sql` and `sql/02_create_tables.sql`, then load the cleaned records using the existing project import process.
3. Run `sql/04_investigation_queries.sql` for business and rule-level summaries.
4. Run `sql/05_validation_queries.sql` and investigate any `FAIL` or nonzero anomaly result.
5. For parity testing, export/diff distinct `(transaction_id, rule_id)` pairs from SQL and Python. Compare R04 only after confirming both coordinate maps match exactly.

## Known limitations

- The data is synthetic; alerts are not confirmed fraud and no fraud ground truth is available.
- The CTE city list duplicates the Python lookup and needs maintenance if the Python coordinates change.
- MySQL execution and SQL/Python pairwise parity remain pending until a populated database is available.
- Text collation and server configuration can affect category comparisons; the R04 mapping comparisons use binary string equality to match Python's exact location-key lookup.

## Contribution summary

SQL Investigation and Business Analysis contribution: reviewed schema and Python detection semantics; prepared 15 business investigation queries; implemented SQL alert summaries for R01–R07 with Python thresholds and ordering semantics; expanded count, key, relationship, category, NULL, index and structure validation; and documented execution and verification status. No schema, Python, ETL, or other teammate files were changed.
