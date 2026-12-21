-- Zippto Night Owl: answers to the 12 business questions
-- Analysis launch date: 28 September 2026 (IST)
-- Night window: 00:00 to 03:59 IST
-- Assumes cleaned_orders is the prepared order-level analysis table.

-- 1. How many unique delivered, non-test orders are in the full 16-week base?
SELECT COUNT(DISTINCT order_id) AS delivered_orders
FROM cleaned_orders;

-- 2. What is net GMV by city after launch?
SELECT
    city_clean,
    SUM(gmv - refund_gmv) AS net_gmv
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY city_clean
ORDER BY net_gmv DESC;

-- 3. What share of post-launch delivered orders happened at night?
SELECT
    100.0 * COUNT(*) FILTER (WHERE hour < 4) / NULLIF(COUNT(*), 0) AS night_share_pct
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30';

-- 4. How does average order value compare between night and day?
SELECT
    CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
    AVG(gmv) AS average_order_value
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;

-- 5. What percentage of orders were delivered within the promised time?
SELECT
    CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
    100.0 * AVG(
        CASE WHEN delivered_minutes <= promised_minutes THEN 1.0 ELSE 0.0 END
    ) AS on_time_pct
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;

-- 6. What is contribution margin per order for night versus day?
-- Night store cost is already allocated in night_store_cost_allocated.
SELECT
    CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
    SUM(variable_margin - night_store_cost_allocated)
        / NULLIF(COUNT(DISTINCT order_id), 0) AS contribution_per_order
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;

-- 7. Which city has the lowest night contribution per order?
SELECT
    city_clean,
    SUM(contribution_margin) / NULLIF(COUNT(DISTINCT order_id), 0)
        AS night_cm_per_order
FROM cleaned_orders
WHERE hour < 4
  AND created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY city_clean
ORDER BY night_cm_per_order
LIMIT 1;

-- 8. What share of night customers placed at least two night orders?
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS night_orders
    FROM cleaned_orders
    WHERE hour < 4
      AND created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
    GROUP BY customer_id
)
SELECT
    100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / NULLIF(COUNT(*), 0) AS repeat_rate_pct
FROM customer_night_orders;

-- 9. How does refund value as a share of GMV compare between night and day?
SELECT
    CASE WHEN hour < 4 THEN 'Night' ELSE 'Day' END AS period,
    100.0 * SUM(refund_gmv) / NULLIF(SUM(gmv), 0) AS refund_rate_pct
FROM cleaned_orders
WHERE created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;

-- 10. How many repeated order rows were removed during preparation?
-- Run against the raw source table before order_id de-duplication.
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM raw_orders;

-- 11. How many raw timestamps were recorded in UTC (values ending in Z)?
SELECT COUNT(*) AS raw_utc_timestamp_rows
FROM raw_orders
WHERE RIGHT(created_at, 1) = 'Z';

-- 12. How many night orders were placed per assigned experiment user?
-- LEFT JOIN retains assigned customers who placed no night orders.
SELECT
    a.experiment_group,
    COUNT(DISTINCT a.customer_id) AS assigned_users,
    COUNT(DISTINCT o.order_id) AS night_orders,
    COUNT(DISTINCT o.order_id) * 1.0
        / NULLIF(COUNT(DISTINCT a.customer_id), 0) AS night_orders_per_assigned_user
FROM experiment_assignment AS a
LEFT JOIN cleaned_orders AS o
    ON o.customer_id = a.customer_id
   AND o.hour < 4
   AND o.created_at_ist >= TIMESTAMPTZ '2026-09-28 00:00:00+05:30'
GROUP BY a.experiment_group
ORDER BY a.experiment_group;
