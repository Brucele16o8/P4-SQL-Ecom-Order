-- Purpose: Check whether the required master/reference tables exist and contain enough data.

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
    seller_id,
    COUNT(*) AS product_count
FROM product
GROUP BY seller_id
HAVING COUNT(*) >= 4
ORDER BY product_count DESC
LIMIT 20;
