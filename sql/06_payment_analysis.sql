-- Purpose: Analyze payment type usage and order payment values.

SELECT
    payment_type,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(payment_value), 2) AS payment_value,
    ROUND(AVG(payment_installments), 2) AS avg_installments
FROM order_payments
GROUP BY payment_type
ORDER BY payment_value DESC;

-- Share of order value by payment type.
WITH payment_totals AS (
    SELECT payment_type, SUM(payment_value) AS value
    FROM order_payments
    GROUP BY payment_type
)
SELECT
    payment_type,
    ROUND(value, 2) AS payment_value,
    ROUND(100.0 * value / NULLIF(SUM(value) OVER (), 0), 2) AS pct_of_total
FROM payment_totals
ORDER BY value DESC;
