-- Question 1
SELECT COUNT(DISTINCT order_id) AS delivered_orders FROM cleaned_orders;

-- Question 2
SELECT city_clean, SUM(gmv-refund_gmv) AS net_gmv FROM cleaned_orders WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1 ORDER BY 2 DESC;

-- Question 3
SELECT 100.0*SUM(CASE WHEN hour<4 THEN 1 ELSE 0 END)/COUNT(*) AS night_share_pct FROM cleaned_orders WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30';

-- Question 4
SELECT CASE WHEN hour<4 THEN 'Night' ELSE 'Day' END AS period, AVG(gmv) AS aov FROM cleaned_orders WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1;

-- Question 5
SELECT CASE WHEN hour<4 THEN 'Night' ELSE 'Day' END AS period, 100.0*AVG(CASE WHEN delivered_minutes<=promised_minutes THEN 1 ELSE 0 END) AS on_time_pct FROM cleaned_orders WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1;

-- Question 6
SELECT CASE WHEN hour<4 THEN 'Night' ELSE 'Day' END AS period, SUM(variable_margin-night_store_cost_allocated)/COUNT(DISTINCT order_id) AS cm_per_order FROM cleaned_orders WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1; -- Add any zero-order store-night costs to Night numerator; this dataset has none.

-- Question 7
SELECT city_clean, SUM(contribution_margin)/COUNT(DISTINCT order_id) AS night_cm_per_order FROM cleaned_orders WHERE hour<4 AND created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1 ORDER BY 2;

-- Question 8
WITH c AS (SELECT customer_id,COUNT(DISTINCT order_id) n FROM cleaned_orders WHERE hour<4 AND created_at_ist>=TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1) SELECT 100.0*AVG(CASE WHEN n>=2 THEN 1 ELSE 0 END) AS repeat_rate_pct FROM c;

-- Question 9
SELECT CASE WHEN hour<4 THEN 'Night' ELSE 'Day' END period,100.0*SUM(refund_gmv)/SUM(gmv) refund_rate_pct FROM cleaned_orders WHERE created_at_ist>=TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1;

-- Question 10
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicate_rows_removed FROM raw_orders;

-- Question 11
SELECT COUNT(*) AS raw_utc_rows FROM raw_orders WHERE RIGHT(created_at,1)='Z';

-- Question 12
SELECT a.experiment_group,COUNT(DISTINCT a.customer_id) AS assigned_users,COUNT(DISTINCT o.order_id)*1.0/COUNT(DISTINCT a.customer_id) AS night_orders_per_assigned_user FROM experiment_assignment a LEFT JOIN cleaned_orders o ON a.customer_id=o.customer_id AND o.hour<4 AND o.created_at_ist>=TIMESTAMPTZ '2026-09-28 00:00:00+05:30' GROUP BY 1;
