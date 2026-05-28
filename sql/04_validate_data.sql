-- Purpose: Validate correctness before scaling to millions of records.

SELECT COUNT(*) AS total_orders FROM orders;
SELECT COUNT(*) AS total_order_items FROM order_items;

-- Each order should have exactly 3 or 4 items.
SELECT
    item_count,
    COUNT(*) AS total_orders
FROM (
    SELECT order_id, COUNT(*) AS item_count
    FROM order_items
    GROUP BY order_id
) x
GROUP BY item_count
ORDER BY item_count;

-- Order total should equal sum of order item subtotals.
SELECT
    COUNT(*) AS wrong_total_orders
FROM orders o
JOIN (
    SELECT order_id, SUM(subtotal)::NUMERIC(12,2) AS calculated_total
    FROM order_items
    GROUP BY order_id
) x ON x.order_id = o.order_id
WHERE o.total_amount <> x.calculated_total;

-- Product seller must match order seller.
SELECT
    COUNT(*) AS wrong_seller_items
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN product p ON p.product_id = oi.product_id
WHERE p.seller_id <> o.seller_id;

-- Order item date must match its parent order date.
SELECT
    COUNT(*) AS wrong_order_item_dates
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE oi.order_date <> o.order_date;

-- Date range check.
SELECT
    MIN(order_date) AS min_order_date,
    MAX(order_date) AS max_order_date
FROM orders;

-- Status distribution check.
SELECT
    status,
    COUNT(*) AS total_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM orders
GROUP BY status
ORDER BY total_orders DESC;
