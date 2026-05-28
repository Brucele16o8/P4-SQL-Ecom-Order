-- Purpose: Prepare and check the required master/reference tables.
-- This keeps existing Project 3-style tables compatible with the Project 4 generator.

ALTER TABLE brand
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

ALTER TABLE category
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

ALTER TABLE seller
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

ALTER TABLE product
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

ALTER TABLE promotion
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

CREATE OR REPLACE FUNCTION set_master_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'trg_brand_updated_at'
          AND tgrelid = 'brand'::regclass
    ) THEN
        CREATE TRIGGER trg_brand_updated_at
        BEFORE UPDATE ON brand
        FOR EACH ROW
        EXECUTE FUNCTION set_master_updated_at();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'trg_category_updated_at'
          AND tgrelid = 'category'::regclass
    ) THEN
        CREATE TRIGGER trg_category_updated_at
        BEFORE UPDATE ON category
        FOR EACH ROW
        EXECUTE FUNCTION set_master_updated_at();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'trg_seller_updated_at'
          AND tgrelid = 'seller'::regclass
    ) THEN
        CREATE TRIGGER trg_seller_updated_at
        BEFORE UPDATE ON seller
        FOR EACH ROW
        EXECUTE FUNCTION set_master_updated_at();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'trg_product_updated_at'
          AND tgrelid = 'product'::regclass
    ) THEN
        CREATE TRIGGER trg_product_updated_at
        BEFORE UPDATE ON product
        FOR EACH ROW
        EXECUTE FUNCTION set_master_updated_at();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgname = 'trg_promotion_updated_at'
          AND tgrelid = 'promotion'::regclass
    ) THEN
        CREATE TRIGGER trg_promotion_updated_at
        BEFORE UPDATE ON promotion
        FOR EACH ROW
        EXECUTE FUNCTION set_master_updated_at();
    END IF;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'discount_percent_valid'
          AND conrelid = 'promotion'::regclass
    ) THEN
        ALTER TABLE promotion
        ADD CONSTRAINT discount_percent_valid
        CHECK (discount_percent >= 0 AND discount_percent <= 100) NOT VALID;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'promo_date_valid'
          AND conrelid = 'promotion'::regclass
    ) THEN
        ALTER TABLE promotion
        ADD CONSTRAINT promo_date_valid
        CHECK (end_date > start_date) NOT VALID;
    END IF;
END;
$$;

SELECT 'brand' AS table_name, COUNT(*) AS row_count FROM brand
UNION ALL
SELECT 'category', COUNT(*) FROM category
UNION ALL
SELECT 'seller', COUNT(*) FROM seller
UNION ALL
SELECT 'product', COUNT(*) FROM product
UNION ALL
SELECT 'promotion', COUNT(*) FROM promotion
UNION ALL
SELECT 'promotion_product', COUNT(*) FROM promotion_product;

-- Sellers with at least 4 products are eligible because each order needs 3 to 4 products.
SELECT
    p.seller_id,
    COUNT(*) AS product_count
FROM product p
JOIN seller s ON s.seller_id = p.seller_id
JOIN brand b ON b.brand_id = p.brand_id
JOIN category c ON c.category_id = p.category_id
WHERE p.is_active
  AND s.is_active
  AND b.is_active
  AND c.is_active
GROUP BY p.seller_id
HAVING COUNT(*) >= 4
ORDER BY product_count DESC
LIMIT 20;
