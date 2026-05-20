-- Purpose: Dynamic business reports using SQL functions and one example procedure.

CREATE OR REPLACE FUNCTION report_monthly_revenue(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP
)
RETURNS TABLE (
    month DATE,
    total_orders BIGINT,
    total_quantity BIGINT,
    total_revenue NUMERIC
)
LANGUAGE sql
AS $$
    SELECT
        date_trunc('month', o.order_date)::date AS month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.quantity)::BIGINT AS total_quantity,
        SUM(oi.subtotal)::NUMERIC(14,2) AS total_revenue
    FROM orders_p o
    JOIN order_items_p oi
      ON oi.order_id = o.order_id
     AND oi.order_date = o.order_date
    WHERE o.order_date >= p_start_date
      AND o.order_date < p_end_date
    GROUP BY date_trunc('month', o.order_date)::date
    ORDER BY month;
$$;

CREATE OR REPLACE FUNCTION report_daily_revenue(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP,
    p_product_ids INT[] DEFAULT NULL
)
RETURNS TABLE (
    date DATE,
    total_orders BIGINT,
    total_quantity BIGINT,
    total_revenue NUMERIC
)
LANGUAGE sql
AS $$
    SELECT
        oi.order_date::date AS date,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        SUM(oi.quantity)::BIGINT AS total_quantity,
        SUM(oi.subtotal)::NUMERIC(14,2) AS total_revenue
    FROM order_items_p oi
    WHERE oi.order_date >= p_start_date
      AND oi.order_date < p_end_date
      AND (p_product_ids IS NULL OR oi.product_id = ANY(p_product_ids))
    GROUP BY oi.order_date::date
    ORDER BY date;
$$;

CREATE OR REPLACE FUNCTION report_seller_performance(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP,
    p_category_id INT DEFAULT NULL,
    p_brand_id INT DEFAULT NULL
)
RETURNS TABLE (
    seller_id INT,
    seller_name VARCHAR,
    total_orders BIGINT,
    total_quantity BIGINT,
    total_revenue NUMERIC
)
LANGUAGE sql
AS $$
    SELECT
        s.seller_id,
        s.seller_name,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(oi.quantity)::BIGINT AS total_quantity,
        SUM(oi.subtotal)::NUMERIC(14,2) AS total_revenue
    FROM orders_p o
    JOIN seller s ON s.seller_id = o.seller_id
    JOIN order_items_p oi
      ON oi.order_id = o.order_id
     AND oi.order_date = o.order_date
    JOIN product p ON p.product_id = oi.product_id
    WHERE o.order_date >= p_start_date
      AND o.order_date < p_end_date
      AND (p_category_id IS NULL OR p.category_id = p_category_id)
      AND (p_brand_id IS NULL OR p.brand_id = p_brand_id)
    GROUP BY s.seller_id, s.seller_name
    ORDER BY total_revenue DESC;
$$;

CREATE OR REPLACE FUNCTION report_top_products_per_brand(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP,
    p_seller_ids INT[] DEFAULT NULL,
    p_limit_per_brand INT DEFAULT 5
)
RETURNS TABLE (
    brand_id INT,
    brand_name VARCHAR,
    product_id INT,
    product_name VARCHAR,
    total_quantity BIGINT,
    total_revenue NUMERIC
)
LANGUAGE sql
AS $$
    WITH product_sales AS (
        SELECT
            b.brand_id,
            b.brand_name,
            p.product_id,
            p.product_name,
            SUM(oi.quantity)::BIGINT AS total_quantity,
            SUM(oi.subtotal)::NUMERIC(14,2) AS total_revenue
        FROM order_items_p oi
        JOIN product p ON p.product_id = oi.product_id
        JOIN brand b ON b.brand_id = p.brand_id
        WHERE oi.order_date >= p_start_date
          AND oi.order_date < p_end_date
          AND (p_seller_ids IS NULL OR p.seller_id = ANY(p_seller_ids))
        GROUP BY b.brand_id, b.brand_name, p.product_id, p.product_name
    ), ranked AS (
        SELECT
            *,
            ROW_NUMBER() OVER (PARTITION BY brand_id ORDER BY total_quantity DESC, total_revenue DESC) AS rn
        FROM product_sales
    )
    SELECT
        ranked.brand_id,
        ranked.brand_name,
        ranked.product_id,
        ranked.product_name,
        ranked.total_quantity,
        ranked.total_revenue
    FROM ranked
    WHERE rn <= p_limit_per_brand
    ORDER BY brand_id, total_quantity DESC;
$$;

CREATE OR REPLACE FUNCTION report_order_status_summary(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP,
    p_seller_ids INT[] DEFAULT NULL,
    p_category_ids INT[] DEFAULT NULL
)
RETURNS TABLE (
    status VARCHAR,
    total_orders BIGINT,
    total_revenue NUMERIC
)
LANGUAGE sql
AS $$
    WITH filtered AS (
        SELECT
            o.order_id,
            o.status,
            CASE
                WHEN p_category_ids IS NULL THEN MAX(o.total_amount)
                ELSE SUM(oi.subtotal)
            END AS revenue
        FROM orders_p o
        LEFT JOIN order_items_p oi
          ON oi.order_id = o.order_id
         AND oi.order_date = o.order_date
        LEFT JOIN product p ON p.product_id = oi.product_id
        WHERE o.order_date >= p_start_date
          AND o.order_date < p_end_date
          AND (p_seller_ids IS NULL OR o.seller_id = ANY(p_seller_ids))
          AND (p_category_ids IS NULL OR p.category_id = ANY(p_category_ids))
        GROUP BY o.order_id, o.status, p_category_ids
    )
    SELECT
        status,
        COUNT(*) AS total_orders,
        SUM(revenue)::NUMERIC(14,2) AS total_revenue
    FROM filtered
    GROUP BY status
    ORDER BY total_orders DESC;
$$;

CREATE TABLE IF NOT EXISTS monthly_revenue_snapshot (
    snapshot_id BIGSERIAL PRIMARY KEY,
    snapshot_created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    month DATE NOT NULL,
    total_orders BIGINT NOT NULL,
    total_quantity BIGINT NOT NULL,
    total_revenue NUMERIC(14,2) NOT NULL
);

CREATE OR REPLACE PROCEDURE refresh_monthly_revenue_snapshot(
    p_start_date TIMESTAMP,
    p_end_date TIMESTAMP
)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM monthly_revenue_snapshot
    WHERE month >= date_trunc('month', p_start_date)::date
      AND month < date_trunc('month', p_end_date)::date;

    INSERT INTO monthly_revenue_snapshot (
        month,
        total_orders,
        total_quantity,
        total_revenue
    )
    SELECT
        month,
        total_orders,
        total_quantity,
        total_revenue
    FROM report_monthly_revenue(p_start_date, p_end_date);
END;
$$;
