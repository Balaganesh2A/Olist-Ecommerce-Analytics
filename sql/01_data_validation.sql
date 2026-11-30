-- Purpose: Check table coverage and duplicate or orphaned business keys.

SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'order_payments', COUNT(*) FROM order_payments
UNION ALL SELECT 'order_reviews', COUNT(*) FROM order_reviews
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'sellers', COUNT(*) FROM sellers;

-- Distinct orders must equal primary order IDs for one-to-one order counting.
SELECT COUNT(*) AS order_rows,
       COUNT(DISTINCT order_id) AS distinct_orders
FROM orders;

-- Identify customer foreign-key orphans.
SELECT o.order_id
FROM orders o
LEFT JOIN customers c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;

-- Identify order-item foreign-key orphans.
SELECT oi.order_id, oi.order_item_id
FROM order_items oi
LEFT JOIN orders o ON o.order_id = oi.order_id
WHERE o.order_id IS NULL;
