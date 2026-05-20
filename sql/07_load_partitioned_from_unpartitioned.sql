-- Purpose: Load partitioned tables from the already generated unpartitioned tables.
-- This keeps the benchmark fair because both versions contain the same data.

INSERT INTO orders_p (
    order_id,
    order_date,
    seller_id,
    status,
    total_amount,
    created_at
)
SELECT
    order_id,
    order_date,
    seller_id,
    status,
    total_amount,
    created_at
FROM orders;

INSERT INTO order_items_p (
    order_item_id,
    order_id,
    product_id,
    order_date,
    quantity,
    unit_price,
    subtotal,
    created_at
)
SELECT
    order_item_id,
    order_id,
    product_id,
    order_date,
    quantity,
    unit_price,
    subtotal,
    created_at
FROM order_items;

ANALYZE orders_p;
ANALYZE order_items_p;
