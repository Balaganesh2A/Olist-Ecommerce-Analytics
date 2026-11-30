-- Purpose: Compare category revenue and identify top-selling categories.

WITH category_sales AS (
    SELECT
        COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown') AS category,
        SUM(oi.price) AS product_revenue,
        COUNT(DISTINCT oi.order_id) AS orders,
        SUM(oi.price + oi.freight_value) AS gross_value
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
    LEFT JOIN product_category_translation t
      ON t.product_category_name = p.product_category_name
    GROUP BY COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown')
),
ranked AS (
    SELECT *,
           RANK() OVER (ORDER BY gross_value DESC) AS revenue_rank
    FROM category_sales
)
SELECT
    revenue_rank,
    category,
    orders,
    ROUND(product_revenue, 2) AS product_revenue,
    ROUND(gross_value, 2) AS gross_value
FROM ranked
ORDER BY revenue_rank
LIMIT 20;
