-- Purpose: Example calls for the dynamic report functions.

SELECT *
FROM report_monthly_revenue('{{ORDER_START_DATE}}', '{{ORDER_END_DATE}}');

SELECT *
FROM report_daily_revenue('2025-09-01', '2025-10-01', NULL);

SELECT *
FROM report_seller_performance('{{ORDER_START_DATE}}', '{{ORDER_END_DATE}}', NULL, NULL)
LIMIT 20;

SELECT *
FROM report_top_products_per_brand('{{ORDER_START_DATE}}', '{{ORDER_END_DATE}}', NULL, 5);

SELECT *
FROM report_order_status_summary('{{ORDER_START_DATE}}', '{{ORDER_END_DATE}}', NULL, NULL);

CALL refresh_monthly_revenue_snapshot('{{ORDER_START_DATE}}', '{{ORDER_END_DATE}}');

SELECT *
FROM monthly_revenue_snapshot
ORDER BY month;
