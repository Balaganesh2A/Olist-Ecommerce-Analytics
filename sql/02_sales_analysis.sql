-- Purpose: Measure total revenue, order values, and monthly sales trends without item-level duplication.

WITH order_revenue AS (
    SELECT order_id, SUM(price + freight_value) AS order_revenue
    FROM order_items
    GROUP BY order_id
),
paid_orders AS (
    SELECT
        o.order_id,
        o.order_purchase_timestamp,
        r.order_revenue
    FROM orders o
    JOIN order_revenue r ON r.order_id = o.order_id
)
SELECT
    (SELECT COUNT(DISTINCT order_id) FROM orders) AS total_orders,
    ROUND(SUM(order_revenue), 2) AS total_revenue,
    ROUND(
        SUM(order_revenue) /
        NULLIF((SELECT COUNT(DISTINCT order_id) FROM orders), 0),
        2
    ) AS average_order_value
FROM paid_orders;

-- Monthly revenue and month-over-month growth.
WITH monthly AS (
    SELECT
        substr(o.order_purchase_timestamp, 1, 7) AS sales_month,
        SUM(oi.price + oi.freight_value) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY substr(o.order_purchase_timestamp, 1, 7)
)
SELECT
    sales_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(revenue - LAG(revenue) OVER (ORDER BY sales_month), 2) AS month_over_month_change,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY sales_month))
        / NULLIF(LAG(revenue) OVER (ORDER BY sales_month), 0),
        2
    ) AS month_over_month_pct
FROM monthly
ORDER BY sales_month;
