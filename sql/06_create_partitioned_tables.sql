-- Purpose: Create monthly range-partitioned transaction tables.
-- We load the same data from orders/order_items later, so before/after comparisons are fair.

DROP TABLE IF EXISTS order_items_p CASCADE;
DROP TABLE IF EXISTS orders_p CASCADE;

CREATE TABLE orders_p (
    order_id BIGINT NOT NULL,
    order_date TIMESTAMP NOT NULL,
    seller_id INT NOT NULL REFERENCES seller(seller_id),
    status VARCHAR(20) NOT NULL CHECK (
        status IN ('PLACED', 'PAID', 'SHIPPED', 'DELIVERED', 'CANCELLED', 'RETURNED')
    ),
    total_amount NUMERIC(12,2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (order_id, order_date)
) PARTITION BY RANGE (order_date);

CREATE TABLE orders_p_2025_08
PARTITION OF orders_p
FOR VALUES FROM ('2025-08-01') TO ('2025-09-01');

CREATE TABLE orders_p_2025_09
PARTITION OF orders_p
FOR VALUES FROM ('2025-09-01') TO ('2025-10-01');

CREATE TABLE orders_p_2025_10
PARTITION OF orders_p
FOR VALUES FROM ('2025-10-01') TO ('2025-11-01');

CREATE TABLE order_items_p (
    order_item_id BIGINT NOT NULL,
    order_id BIGINT NOT NULL,
    product_id INT NOT NULL REFERENCES product(product_id),
    order_date TIMESTAMP NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),
    subtotal NUMERIC(12,2) GENERATED ALWAYS AS (quantity * unit_price) STORED,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (order_item_id, order_date),
    FOREIGN KEY (order_id, order_date) REFERENCES orders_p(order_id, order_date)
) PARTITION BY RANGE (order_date);

CREATE TABLE order_items_p_2025_08
PARTITION OF order_items_p
FOR VALUES FROM ('2025-08-01') TO ('2025-09-01');

CREATE TABLE order_items_p_2025_09
PARTITION OF order_items_p
FOR VALUES FROM ('2025-09-01') TO ('2025-10-01');

CREATE TABLE order_items_p_2025_10
PARTITION OF order_items_p
FOR VALUES FROM ('2025-10-01') TO ('2025-11-01');
