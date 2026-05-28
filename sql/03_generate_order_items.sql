-- Purpose: Generate 3 to 4 order_items per order.
-- Requirement: every product must belong to the same seller as the order.

CREATE TEMP TABLE tmp_products_by_seller AS
SELECT
    p.seller_id,
    p.product_id,
    COALESCE(p.price, 0)::NUMERIC(10,2) AS price,
    ROW_NUMBER() OVER (PARTITION BY p.seller_id ORDER BY p.product_id) AS product_position,
    COUNT(*) OVER (PARTITION BY p.seller_id) AS product_count
FROM product p
JOIN seller s ON s.seller_id = p.seller_id
JOIN brand b ON b.brand_id = p.brand_id
JOIN category c ON c.category_id = p.category_id
WHERE p.is_active
  AND s.is_active
  AND b.is_active
  AND c.is_active;

CREATE INDEX tmp_idx_products_by_seller
ON tmp_products_by_seller (seller_id, product_position);

CREATE TEMP TABLE tmp_seller_product_counts AS
SELECT
    seller_id,
    COUNT(*)::INT AS product_count
FROM tmp_products_by_seller
GROUP BY seller_id
HAVING COUNT(*) >= 4;

CREATE INDEX tmp_idx_seller_product_counts
ON tmp_seller_product_counts (seller_id);

INSERT INTO order_items (
    order_id,
    product_id,
    order_date,
    quantity,
    unit_price,
    created_at
)
SELECT
    o.order_id,
    p.product_id,
    o.order_date,
    q.quantity,
    p.price AS unit_price,
    CURRENT_TIMESTAMP AS created_at
FROM orders o
JOIN tmp_seller_product_counts spc
  ON spc.seller_id = o.seller_id
CROSS JOIN LATERAL (
    SELECT
        CASE WHEN random() < 0.5 THEN 3 ELSE 4 END AS item_count,
        floor(random() * spc.product_count)::INT AS start_offset
) choice
CROSS JOIN LATERAL generate_series(1, choice.item_count) AS item(item_number)
JOIN tmp_products_by_seller p
  ON p.seller_id = o.seller_id
 AND p.product_position = ((choice.start_offset + item.item_number - 1) % spc.product_count) + 1
CROSS JOIN LATERAL (
    SELECT (1 + floor(random() * 5))::INT AS quantity
) q;

UPDATE orders o
SET total_amount = calculated.total_amount
FROM (
    SELECT
        order_id,
        SUM(subtotal)::NUMERIC(12,2) AS total_amount
    FROM order_items
    GROUP BY order_id
) calculated
WHERE calculated.order_id = o.order_id;

DROP TABLE IF EXISTS tmp_products_by_seller;
DROP TABLE IF EXISTS tmp_seller_product_counts;
