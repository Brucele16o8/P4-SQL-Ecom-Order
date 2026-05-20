-- Purpose: Generate orders using PostgreSQL set-based SQL.
-- Controlled by TARGET_ORDERS from environment variables or a local .env file.

INSERT INTO orders (
    order_date,
    seller_id,
    status,
    total_amount,
    created_at
)
WITH seller_pool AS (
    SELECT array_agg(seller_id ORDER BY seller_id) AS seller_ids
    FROM (
        SELECT seller_id
        FROM product
        GROUP BY seller_id
        HAVING COUNT(*) >= 4
    ) eligible_sellers
), generated AS (
    SELECT
        gs.n,
        random() AS date_r,
        random() AS seller_r,
        random() AS status_r
    FROM generate_series(1, {{TARGET_ORDERS}}::BIGINT) AS gs(n)
)
SELECT
    TIMESTAMP '2025-08-01'
        + generated.date_r * (TIMESTAMP '2025-11-01' - TIMESTAMP '2025-08-01') AS order_date,
    seller_pool.seller_ids[
        1 + floor(generated.seller_r * array_length(seller_pool.seller_ids, 1))::INT
    ] AS seller_id,
    CASE
        WHEN generated.status_r < 0.05 THEN 'PLACED'
        WHEN generated.status_r < 0.09 THEN 'PAID'
        WHEN generated.status_r < 0.20 THEN 'SHIPPED'
        WHEN generated.status_r < 0.90 THEN 'DELIVERED'
        WHEN generated.status_r < 0.97 THEN 'CANCELLED'
        ELSE 'RETURNED'
    END AS status,
    0::NUMERIC(12,2) AS total_amount,
    CURRENT_TIMESTAMP AS created_at
FROM generated
CROSS JOIN seller_pool;
