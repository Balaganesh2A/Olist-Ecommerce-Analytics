-- Purpose: Analyze unique customers and rank customer purchasing behavior.

SELECT
    COUNT(DISTINCT customer_unique_id) AS unique_customers,
    COUNT(DISTINCT o.customer_id) AS unique_customer_accounts
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id;

-- Customer value, order count, and value rank.
WITH customer_value AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count,
        SUM(oi.price + oi.freight_value) AS lifetime_value
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY c.customer_unique_id
)
SELECT
    customer_unique_id,
    order_count,
    ROUND(lifetime_value, 2) AS lifetime_value,
    RANK() OVER (ORDER BY lifetime_value DESC) AS value_rank
FROM customer_value
ORDER BY lifetime_value DESC
LIMIT 20;

-- Repeat-customer segmentation.
WITH customer_orders AS (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS orders
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    GROUP BY c.customer_unique_id
)
SELECT
    CASE
        WHEN orders = 1 THEN 'One-time'
        WHEN orders <= 3 THEN 'Repeat'
        ELSE 'Highly repeat'
    END AS segment,
    COUNT(*) AS customers
FROM customer_orders
GROUP BY 1
ORDER BY customers DESC;
