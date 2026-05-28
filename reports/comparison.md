# Partition and index performance report

Generated from saved `EXPLAIN (ANALYZE, BUFFERS)` output files.
The baseline uses unpartitioned `orders` and `order_items`; the optimized run uses monthly partitioned `orders_p` and `order_items_p` with indexes.

## Summary

| Metric | Result |
|---|---:|
| Benchmark queries compared | 8 |
| Faster after partition + indexes | 3 |
| Slower after partition + indexes | 5 |
| Same execution time | 0 |
| Best improvement | Query 4: Order with highest total_amount (13.64x) |

## Before and after table

| # | Benchmark query | Before: unpartitioned execution | After: partitioned + indexed execution | Change | Speedup | Result | Optimization evidence |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | Total revenue per month | 1022.510 ms | 1345.174 ms | 31.56% slower | 0.76x | Slower | Monthly partitions on `orders_p`; no selective filter, so all partitions are scanned. |
| 2 | Orders filtered by seller and September date range | 54.196 ms | 40.856 ms | 24.61% faster | 1.33x | Faster | September partition pruning plus `orders_p(seller_id, order_date)` index scan. |
| 3 | Order items filtered by product_id | 125.881 ms | 371.995 ms | 195.51% slower | 0.34x | Slower | Per-partition `order_items_p(product_id)` index scans; no date filter, so all partitions are checked. |
| 4 | Order with highest total_amount | 195.887 ms | 14.362 ms | 92.67% faster | 13.64x | Faster | `orders_p(total_amount DESC)` index scans with `LIMIT 1`. |
| 5 | Products with highest quantity sold | 1032.834 ms | 1295.462 ms | 25.43% slower | 0.80x | Slower | Partitioned `order_items_p` aggregate; no selective filter, so all item rows are scanned. |
| 6 | Orders by seller in October | 262.169 ms | 101.244 ms | 61.38% faster | 2.59x | Faster | October partition pruning on `orders_p_2025_10`. |
| 7 | Revenue per product per month | 2908.111 ms | 5500.522 ms | 89.14% slower | 0.53x | Slower | Partitioned `order_items_p` monthly aggregate; all item rows are scanned. |
| 8 | Products sold per seller | 3836.464 ms | 4379.487 ms | 14.15% slower | 0.88x | Slower | Partitioned `order_items_p` seller aggregate; all item rows are scanned. |

## Planning time reference

| # | Benchmark query | Before planning | After planning | Plan files |
|---:|---|---:|---:|---|
| 1 | Total revenue per month | 0.351 ms | 1.481 ms | `baseline/q01_total_revenue_per_month.txt`, `optimized/q01_total_revenue_per_month.txt` |
| 2 | Orders filtered by seller and September date range | 0.121 ms | 1.253 ms | `baseline/q02_orders_filtered_by_seller_and_date.txt`, `optimized/q02_orders_filtered_by_seller_and_date.txt` |
| 3 | Order items filtered by product_id | 0.186 ms | 0.801 ms | `baseline/q03_filter_order_item_by_product_id.txt`, `optimized/q03_filter_order_item_by_product_id.txt` |
| 4 | Order with highest total_amount | 0.060 ms | 0.135 ms | `baseline/q04_order_with_highest_total_amount.txt`, `optimized/q04_order_with_highest_total_amount.txt` |
| 5 | Products with highest quantity sold | 0.641 ms | 0.518 ms | `baseline/q05_products_with_highest_quantity_sold.txt`, `optimized/q05_products_with_highest_quantity_sold.txt` |
| 6 | Orders by seller in October | 0.683 ms | 1.198 ms | `baseline/q06_orders_by_seller_in_october.txt`, `optimized/q06_orders_by_seller_in_october.txt` |
| 7 | Revenue per product per month | 0.344 ms | 0.232 ms | `baseline/q07_revenue_per_product_per_month.txt`, `optimized/q07_revenue_per_product_per_month.txt` |
| 8 | Products sold per seller | 0.526 ms | 1.560 ms | `baseline/q08_products_sold_per_seller.txt`, `optimized/q08_products_sold_per_seller.txt` |
