-- Purpose: Measure customer satisfaction and identify low-score review patterns.

SELECT
    COUNT(*) AS review_rows,
    COUNT(DISTINCT order_id) AS reviewed_orders,
    ROUND(AVG(review_score), 2) AS average_review_score
FROM order_reviews;

-- Review-score distribution.
SELECT
    review_score,
    COUNT(*) AS reviews,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;

-- Lowest reviewed categories, requiring at least 100 reviewed orders.
SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown') AS category,
    COUNT(DISTINCT r.order_id) AS reviewed_orders,
    ROUND(AVG(r.review_score), 2) AS average_review_score
FROM order_reviews r
JOIN order_items oi ON oi.order_id = r.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN product_category_translation t
  ON t.product_category_name = p.product_category_name
GROUP BY COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown')
HAVING COUNT(DISTINCT r.order_id) >= 100
ORDER BY average_review_score ASC
LIMIT 20;
