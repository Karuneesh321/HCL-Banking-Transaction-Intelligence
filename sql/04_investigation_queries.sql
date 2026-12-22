USE banking_transaction_system;

-- MySQL 8.0+ (CTEs and window functions).
-- 01. Core record counts
SELECT (SELECT COUNT(*) FROM Customers) AS total_customers,
       (SELECT COUNT(*) FROM Branches) AS total_branches,
       (SELECT COUNT(*) FROM Accounts) AS total_accounts,
       (SELECT COUNT(*) FROM Transactions) AS total_transactions;

-- 02. Account distribution by type
SELECT account_type, COUNT(*) AS account_count
FROM Accounts GROUP BY account_type ORDER BY account_count DESC;

-- 03. Account distribution by status
SELECT account_status, COUNT(*) AS account_count
FROM Accounts GROUP BY account_status ORDER BY account_count DESC;

-- 04. Transactions by type; amounts are attempted values across statuses.
SELECT transaction_type, COUNT(*) AS transaction_count,
       COALESCE(SUM(transaction_amount), 0) AS attempted_value
FROM Transactions GROUP BY transaction_type ORDER BY transaction_count DESC;

-- 05. Transactions by channel/mode
SELECT transaction_mode, COUNT(*) AS transaction_count,
       COALESCE(SUM(transaction_amount), 0) AS attempted_value
FROM Transactions GROUP BY transaction_mode ORDER BY transaction_count DESC;

-- 06. Transaction outcome mix. Success value is settled; other statuses are attempts only.
SELECT transaction_status, COUNT(*) AS transaction_count,
       COALESCE(SUM(transaction_amount), 0) AS transaction_value
FROM Transactions GROUP BY transaction_status ORDER BY transaction_count DESC;

-- 07. Daily transaction volume and attempted value
SELECT transaction_date, COUNT(*) AS transaction_count,
       COALESCE(SUM(transaction_amount), 0) AS attempted_value,
       COALESCE(SUM(CASE WHEN transaction_status='Success' THEN transaction_amount ELSE 0 END),0) AS successful_value
FROM Transactions GROUP BY transaction_date ORDER BY transaction_date;

-- 08. Monthly transaction trend
SELECT DATE_FORMAT(transaction_date,'%Y-%m') AS transaction_month,
       COUNT(*) AS transaction_count, COALESCE(SUM(transaction_amount),0) AS attempted_value,
       COALESCE(SUM(CASE WHEN transaction_status='Success' THEN transaction_amount ELSE 0 END),0) AS successful_value
FROM Transactions GROUP BY DATE_FORMAT(transaction_date,'%Y-%m') ORDER BY transaction_month;

-- 09. Top 10 customers by attempted transaction value
SELECT c.customer_id,c.customer_name,COUNT(t.transaction_id) AS transaction_count,
       COALESCE(SUM(t.transaction_amount),0) AS attempted_value,
       COALESCE(SUM(CASE WHEN t.transaction_status='Success' THEN t.transaction_amount ELSE 0 END),0) AS successful_value
FROM Customers c LEFT JOIN Accounts a ON a.customer_id=c.customer_id
LEFT JOIN Transactions t ON t.account_id=a.account_id
GROUP BY c.customer_id,c.customer_name ORDER BY attempted_value DESC LIMIT 10;

-- 10. Top 10 accounts by activity (transaction count, then attempted value)
SELECT a.account_id,a.customer_id,COUNT(t.transaction_id) AS transaction_count,
       COALESCE(SUM(t.transaction_amount),0) AS attempted_value
FROM Accounts a LEFT JOIN Transactions t ON t.account_id=a.account_id
GROUP BY a.account_id,a.customer_id ORDER BY transaction_count DESC,attempted_value DESC LIMIT 10;

-- 11. High-value transactions; same amount threshold as Python R01, including NULL-time rows.
SELECT transaction_id,account_id,transaction_date,transaction_time,transaction_amount,
       transaction_type,transaction_mode,transaction_status
FROM Transactions WHERE transaction_amount>=200000 ORDER BY transaction_amount DESC;

-- 12. Failed and pending attempts by status, type and channel
SELECT transaction_status,transaction_type,transaction_mode,COUNT(*) AS transaction_count,
       COALESCE(SUM(transaction_amount),0) AS attempted_value
FROM Transactions WHERE transaction_status IN ('Failed','Pending')
GROUP BY transaction_status,transaction_type,transaction_mode
ORDER BY transaction_status,transaction_count DESC;

-- 13. Branch performance, retaining accounts with no branch assignment and zero activity.
SELECT b.branch_id,b.branch_name,COUNT(t.transaction_id) AS transaction_count,
       COALESCE(SUM(t.transaction_amount),0) AS attempted_value,
       COALESCE(SUM(t.transaction_status='Success'),0) AS successful_count,
       COALESCE(SUM(t.transaction_status='Failed'),0) AS failed_count,
       COALESCE(SUM(t.transaction_status='Pending'),0) AS pending_count
FROM Accounts a LEFT JOIN Branches b ON b.branch_id=a.branch_id
LEFT JOIN Transactions t ON t.account_id=a.account_id
GROUP BY b.branch_id,b.branch_name ORDER BY attempted_value DESC;

-- 14. Customer-level account and transaction summary (includes customers without accounts).
SELECT c.customer_id,c.customer_name,COUNT(DISTINCT a.account_id) AS account_count,
       COUNT(t.transaction_id) AS transaction_count,
       COALESCE(SUM(t.transaction_amount),0) AS attempted_value,
       COALESCE(SUM(CASE WHEN t.transaction_status='Success' THEN t.transaction_amount ELSE 0 END),0) AS successful_value,
       COALESCE(SUM(t.transaction_status='Failed'),0) AS failed_count,
       COALESCE(SUM(t.transaction_status='Pending'),0) AS pending_count
FROM Customers c LEFT JOIN Accounts a ON a.customer_id=c.customer_id
LEFT JOIN Transactions t ON t.account_id=a.account_id
GROUP BY c.customer_id,c.customer_name ORDER BY attempted_value DESC;

-- 15. Python-equivalent rule alerts. A transaction/rule pair is counted once.
-- R01 is evaluated over every row, including rows with missing timestamps, as Python does.
-- R02 is rolling and inclusive: current row plus prior rows in the last 10 minutes;
-- ordering ties break by transaction_id. R03 flags only positions 11+ per account/date.
-- R04 uses the exact Python 20-city lookup; unknown city pairs are not evaluated.
-- R05 requires the immediately preceding three rows all to be failures in-window.
-- R07 history frames end one row before current, and include only successful debits.
WITH city_coordinates AS (
 SELECT 'Bengaluru' AS city,12.9716 AS lat,77.5946 AS lon UNION ALL SELECT 'Mumbai',19.0760,72.8777
 UNION ALL SELECT 'Delhi',28.6139,77.2090 UNION ALL SELECT 'Chennai',13.0827,80.2707
 UNION ALL SELECT 'Hyderabad',17.3850,78.4867 UNION ALL SELECT 'Kolkata',22.5726,88.3639
 UNION ALL SELECT 'Pune',18.5204,73.8567 UNION ALL SELECT 'Ahmedabad',23.0225,72.5714
 UNION ALL SELECT 'Jaipur',26.9124,75.7873 UNION ALL SELECT 'Lucknow',26.8467,80.9462
 UNION ALL SELECT 'Surat',21.1702,72.8311 UNION ALL SELECT 'Nagpur',21.1458,79.0882
 UNION ALL SELECT 'Patna',25.5941,85.1376 UNION ALL SELECT 'Kochi',9.9312,76.2673
 UNION ALL SELECT 'Mysuru',12.2958,76.6394 UNION ALL SELECT 'Mangaluru',12.9141,74.8560
 UNION ALL SELECT 'Belagavi',15.8497,74.4977 UNION ALL SELECT 'Hubballi',15.3647,75.1240
 UNION ALL SELECT 'Coimbatore',11.0168,76.9558 UNION ALL SELECT 'Thiruvananthapuram',8.5241,76.9366
), ordered AS (
 SELECT t.*,TIMESTAMP(t.transaction_date,t.transaction_time) AS txn_ts,
        ROW_NUMBER() OVER (PARTITION BY t.account_id,t.transaction_date ORDER BY t.transaction_time,t.transaction_id) AS daily_n,
        (SELECT COUNT(*) FROM Transactions r WHERE r.account_id=t.account_id
          AND TIMESTAMP(r.transaction_date,r.transaction_time)>=TIMESTAMP(t.transaction_date,t.transaction_time)-INTERVAL 10 MINUTE
          AND TIMESTAMP(r.transaction_date,r.transaction_time)<=TIMESTAMP(t.transaction_date,t.transaction_time)
          AND (r.transaction_date<t.transaction_date OR (r.transaction_date=t.transaction_date AND
               (r.transaction_time<t.transaction_time OR (r.transaction_time=t.transaction_time AND r.transaction_id<=t.transaction_id))))) AS rapid_n,
        LAG(t.transaction_status,1) OVER (PARTITION BY t.account_id ORDER BY t.transaction_date,t.transaction_time,t.transaction_id) AS s1,
        LAG(t.transaction_status,2) OVER (PARTITION BY t.account_id ORDER BY t.transaction_date,t.transaction_time,t.transaction_id) AS s2,
        LAG(t.transaction_status,3) OVER (PARTITION BY t.account_id ORDER BY t.transaction_date,t.transaction_time,t.transaction_id) AS s3,
        LAG(TIMESTAMP(t.transaction_date,t.transaction_time),3) OVER (PARTITION BY t.account_id ORDER BY t.transaction_date,t.transaction_time,t.transaction_id) AS ts3
 FROM Transactions t WHERE t.transaction_date IS NOT NULL AND t.transaction_time IS NOT NULL
), debit_history AS (
 SELECT o.*,
        COUNT(CASE WHEN LOWER(transaction_type)='debit' AND LOWER(transaction_status)='success' THEN 1 END)
          OVER (PARTITION BY account_id ORDER BY transaction_date,transaction_time,transaction_id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prev_debits,
        AVG(CASE WHEN LOWER(transaction_type)='debit' AND LOWER(transaction_status)='success' THEN transaction_amount END)
          OVER (PARTITION BY account_id ORDER BY transaction_date,transaction_time,transaction_id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prior_avg
 FROM ordered o
), candidate AS (
 SELECT transaction_id,account_id,'R01' AS rule_id FROM Transactions WHERE transaction_amount>=200000
 UNION ALL SELECT transaction_id,account_id,'R02' FROM debit_history WHERE rapid_n>=5
 UNION ALL SELECT transaction_id,account_id,'R03' FROM debit_history WHERE daily_n>10
 UNION ALL SELECT cur.transaction_id,cur.account_id,'R04'
 FROM ordered cur JOIN city_coordinates cc ON BINARY cc.city=BINARY cur.transaction_location
 JOIN ordered prev ON prev.account_id=cur.account_id AND (prev.transaction_date<cur.transaction_date OR (prev.transaction_date=cur.transaction_date AND (prev.transaction_time<cur.transaction_time OR (prev.transaction_time=cur.transaction_time AND prev.transaction_id<cur.transaction_id))))
   AND prev.txn_ts>=cur.txn_ts-INTERVAL 30 MINUTE AND BINARY prev.transaction_location<>BINARY cur.transaction_location
 JOIN city_coordinates cp ON BINARY cp.city=BINARY prev.transaction_location
 WHERE 6371*2*ASIN(SQRT(LEAST(1,
   POWER(SIN(RADIANS(cp.lat-cc.lat)/2),2)+COS(RADIANS(cc.lat))*COS(RADIANS(cp.lat))*POWER(SIN(RADIANS(cp.lon-cc.lon)/2),2))))>=300
 UNION ALL SELECT transaction_id,account_id,'R05' FROM ordered
 WHERE LOWER(transaction_status)='success' AND LOWER(s1)='failed' AND LOWER(s2)='failed' AND LOWER(s3)='failed'
   AND ts3>=txn_ts-INTERVAL 30 MINUTE
 UNION ALL SELECT t.transaction_id,t.account_id,'R06' FROM Transactions t JOIN Accounts a ON a.account_id=t.account_id
 WHERE LOWER(a.account_status) IN ('inactive','blocked')
 UNION ALL SELECT transaction_id,account_id,'R07' FROM debit_history
 WHERE LOWER(transaction_type)='debit' AND LOWER(transaction_status)='success'
   AND prev_debits>=10 AND prior_avg>0 AND transaction_amount>5*prior_avg
), dedup AS (SELECT DISTINCT transaction_id,account_id,rule_id FROM candidate)
SELECT rule_id,COUNT(*) AS total_alerts,COUNT(DISTINCT transaction_id) AS unique_suspicious_transactions,
       COUNT(DISTINCT account_id) AS affected_accounts
FROM dedup GROUP BY rule_id ORDER BY rule_id;
