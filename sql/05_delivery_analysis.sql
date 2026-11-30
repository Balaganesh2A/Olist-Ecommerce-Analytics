-- Purpose: Measure delivery performance and identify late delivered orders.

SELECT
    COUNT(*) AS delivered_orders,
    ROUND(100.0 * SUM(
        CASE WHEN date(order_delivered_customer_date) > date(order_estimated_delivery_date)
             THEN 1 ELSE 0 END
    ) / NULLIF(COUNT(*), 0), 2) AS late_delivery_pct,
    ROUND(AVG(julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp)), 2) AS avg_delivery_days,
    ROUND(AVG(julianday(order_delivered_customer_date) - julianday(order_estimated_delivery_date)), 2) AS avg_vs_estimate_days
FROM orders
WHERE order_delivered_customer_date IS NOT NULL
  AND order_estimated_delivery_date IS NOT NULL;

-- Delivery performance by customer state.
SELECT
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(100.0 * SUM(
        CASE WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date)
             THEN 1 ELSE 0 END
    ) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS late_delivery_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(DISTINCT o.order_id) >= 100
ORDER BY late_delivery_pct DESC;
