-- name: q01_total_revenue_per_month
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    date_trunc('month', order_date)::date AS month,
    COUNT(*) AS total_orders,
    SUM(total_amount) AS total_revenue
FROM orders_p
GROUP BY date_trunc('month', order_date)::date
ORDER BY month;

-- name: q02_orders_filtered_by_seller_and_date
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    order_id,
    order_date,
    seller_id,
    status,
    total_amount
FROM orders_p
WHERE seller_id = {{BENCHMARK_SELLER_ID}}
  AND order_date >= TIMESTAMP '2025-09-01'
  AND order_date < TIMESTAMP '2025-10-01'
ORDER BY order_date;

-- name: q03_filter_order_item_by_product_id
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    subtotal
FROM order_items_p
WHERE product_id = {{BENCHMARK_PRODUCT_ID}};

-- name: q04_order_with_highest_total_amount
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    order_id,
    order_date,
    seller_id,
    status,
    total_amount
FROM orders_p
ORDER BY total_amount DESC
LIMIT 1;

-- name: q05_products_with_highest_quantity_sold
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    p.product_id,
    p.product_name,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS total_revenue
FROM order_items_p oi
JOIN product p ON p.product_id = oi.product_id
GROUP BY p.product_id, p.product_name
ORDER BY total_quantity_sold DESC
LIMIT 20;

-- name: q06_orders_by_seller_in_october
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    s.seller_id,
    s.seller_name,
    COUNT(*) AS total_orders,
    SUM(o.total_amount) AS total_revenue
FROM orders_p o
JOIN seller s ON s.seller_id = o.seller_id
WHERE o.order_date >= TIMESTAMP '2025-10-01'
  AND o.order_date < TIMESTAMP '2025-11-01'
GROUP BY s.seller_id, s.seller_name
ORDER BY total_orders DESC;

-- name: q07_revenue_per_product_per_month
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    date_trunc('month', oi.order_date)::date AS month,
    p.product_id,
    p.product_name,
    SUM(oi.quantity) AS total_quantity,
    SUM(oi.subtotal) AS total_revenue
FROM order_items_p oi
JOIN product p ON p.product_id = oi.product_id
GROUP BY date_trunc('month', oi.order_date)::date, p.product_id, p.product_name
ORDER BY month, total_revenue DESC;

-- name: q08_products_sold_per_seller
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    s.seller_id,
    s.seller_name,
    COUNT(DISTINCT oi.product_id) AS distinct_products_sold,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS total_revenue
FROM order_items_p oi
JOIN product p ON p.product_id = oi.product_id
JOIN seller s ON s.seller_id = p.seller_id
GROUP BY s.seller_id, s.seller_name
ORDER BY total_revenue DESC;
