# Project 04 requirements check

Generated at: `2026-05-28T21:07:22`

| requirement | expected | actual | status |
| --- | --- | --- | --- |
| Orders volume is between 2.5M and 3M | 2,500,000 <= orders <= 3,000,000 | 2,500,000 | PASS |
| Order items generated | 3 to 4 items per order | 8,949,503 rows; item count range 3-4 | PASS |
| Products belong to the same seller as the order | 0 mismatched seller rows | 0 | PASS |
| Order total equals sum of order item subtotals | 0 incorrect totals | 0 | PASS |
| Order item dates match parent order dates | 0 mismatched order item dates | 0 | PASS |
| Order dates are in the required range | 2025-08-01 <= order_date < 2025-11-01 | 2025-08-01 00:00:00.943959 to 2025-10-31 23:59:59.423544 | PASS |
| Monthly partitions exist | 6 expected partitions for orders and order_items | 6 partitions found | PASS |
| Partitioned tables contain the same data volume | orders/orders_p and order_items/order_items_p match | orders_p=2,500,000; order_items_p=8,949,503 | PASS |
| order_items product_id index exists | At least one product_id index on partitioned order_items | 8 matching indexes | PASS |
| Required benchmark plans saved | 8 baseline and 8 optimized plan files | baseline=8; optimized=8 | PASS |
| Comparison report generated | reports/comparison.md contains 8 complete before/after rows | complete | PASS |
| Dynamic report functions/procedure exist | 5 functions and 1 procedure | functions=5; procedures=1 | PASS |

## DataGrip connection

| field | value |
| --- | --- |
| Host | localhost |
| Port | 5434 |
| Database | ecom_order_bench |
| User | postgres |
