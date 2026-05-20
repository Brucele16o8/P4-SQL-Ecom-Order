-- Purpose: Create indexes after loading data.
-- Creating indexes after bulk load is usually faster than maintaining them during insert.

-- Required by assignment: product_id index on order_item table.
CREATE INDEX IF NOT EXISTS idx_order_items_p_product_id
ON order_items_p (product_id);

-- Useful for seller/date filters.
CREATE INDEX IF NOT EXISTS idx_orders_p_seller_date
ON orders_p (seller_id, order_date);

-- Useful for date filters and monthly reports.
CREATE INDEX IF NOT EXISTS idx_orders_p_order_date
ON orders_p (order_date);

-- Useful for joins back to orders.
CREATE INDEX IF NOT EXISTS idx_order_items_p_order_date_order_id
ON order_items_p (order_date, order_id);

-- Useful for product revenue per month.
CREATE INDEX IF NOT EXISTS idx_order_items_p_product_date
ON order_items_p (product_id, order_date);

-- Useful for highest order query.
CREATE INDEX IF NOT EXISTS idx_orders_p_total_amount_desc
ON orders_p (total_amount DESC);

ANALYZE orders_p;
ANALYZE order_items_p;
