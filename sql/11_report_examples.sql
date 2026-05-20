-- Purpose: Example calls for the dynamic report functions.

SELECT *
FROM report_monthly_revenue('2025-08-01', '2025-11-01');

SELECT *
FROM report_daily_revenue('2025-09-01', '2025-10-01', NULL);

SELECT *
FROM report_seller_performance('2025-08-01', '2025-11-01', NULL, NULL)
LIMIT 20;

SELECT *
FROM report_top_products_per_brand('2025-08-01', '2025-11-01', NULL, 5);

SELECT *
FROM report_order_status_summary('2025-08-01', '2025-11-01', NULL, NULL);

CALL refresh_monthly_revenue_snapshot('2025-08-01', '2025-11-01');

SELECT *
FROM monthly_revenue_snapshot
ORDER BY month;
