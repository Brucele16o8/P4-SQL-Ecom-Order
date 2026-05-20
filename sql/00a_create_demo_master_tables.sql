-- Purpose: Optional local demo schema.
-- Use this only when your database does not already have the required master tables.

DROP TABLE IF EXISTS promotion_product CASCADE;
DROP TABLE IF EXISTS promotion CASCADE;
DROP TABLE IF EXISTS product CASCADE;
DROP TABLE IF EXISTS seller CASCADE;
DROP TABLE IF EXISTS category CASCADE;
DROP TABLE IF EXISTS brand CASCADE;

CREATE TABLE brand (
    brand_id SERIAL PRIMARY KEY,
    brand_name VARCHAR(200) NOT NULL UNIQUE
);

CREATE TABLE category (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(200) NOT NULL UNIQUE
);

CREATE TABLE seller (
    seller_id SERIAL PRIMARY KEY,
    seller_name VARCHAR(250) NOT NULL
);

CREATE TABLE product (
    product_id SERIAL PRIMARY KEY,
    seller_id INT NOT NULL REFERENCES seller(seller_id),
    brand_id INT NOT NULL REFERENCES brand(brand_id),
    category_id INT NOT NULL REFERENCES category(category_id),
    product_name VARCHAR(300) NOT NULL,
    price NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE promotion (
    promotion_id SERIAL PRIMARY KEY,
    promotion_name VARCHAR(250) NOT NULL,
    discount_percent NUMERIC(5,2) NOT NULL CHECK (discount_percent >= 0),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
);

CREATE TABLE promotion_product (
    promotion_id INT NOT NULL REFERENCES promotion(promotion_id),
    product_id INT NOT NULL REFERENCES product(product_id),
    PRIMARY KEY (promotion_id, product_id)
);

CREATE INDEX idx_product_seller_id ON product(seller_id);
CREATE INDEX idx_product_brand_id ON product(brand_id);
CREATE INDEX idx_product_category_id ON product(category_id);
