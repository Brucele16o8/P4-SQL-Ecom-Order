# Partition and index performance report

Generated from saved `EXPLAIN (ANALYZE, BUFFERS)` output files.
The baseline uses unpartitioned `orders` and `order_items`; the optimized run uses monthly partitioned `orders_p` and `order_items_p` with indexes.

## Summary

| Metric | Result |
|---|---:|
| Benchmark queries compared | 8 |
| Faster after partition + indexes | 4 |
| Slower after partition + indexes | 4 |
| Same execution time | 0 |
| Best improvement | Query 4: Order with highest total_amount (323.71x) |

## Before and after table

| # | Benchmark query | Before: unpartitioned execution | After: partitioned + indexed execution | Change | Speedup | Result | Optimization evidence |
|---:|---|---:|---:|---:|---:|---|---|
| 1 | Total revenue per month | 1228.993 ms | 1124.170 ms | 8.53% faster | 1.09x | Faster | Monthly partitions on `orders_p`; no selective filter, so all partitions are scanned. |
| 2 | Orders filtered by seller and September date range | 75.113 ms | 57.743 ms | 23.13% faster | 1.30x | Faster | September partition pruning plus `orders_p(seller_id, order_date)` index scan. |
| 3 | Order items filtered by product_id | 178.072 ms | 259.525 ms | 45.74% slower | 0.69x | Slower | Per-partition `order_items_p(product_id)` index scans; no date filter, so all partitions are checked. |
| 4 | Order with highest total_amount | 166.712 ms | 0.515 ms | 99.69% faster | 323.71x | Faster | `orders_p(total_amount DESC)` index scans with `LIMIT 1`. |
| 5 | Products with highest quantity sold | 1035.411 ms | 1688.693 ms | 63.09% slower | 0.61x | Slower | Partitioned `order_items_p` aggregate; no selective filter, so all item rows are scanned. |
| 6 | Orders by seller in October | 147.315 ms | 139.317 ms | 5.43% faster | 1.06x | Faster | October partition pruning on `orders_p_2025_10`. |
| 7 | Revenue per product per month | 2576.031 ms | 3607.017 ms | 40.02% slower | 0.71x | Slower | Partitioned `order_items_p` monthly aggregate; all item rows are scanned. |
| 8 | Products sold per seller | 3794.282 ms | 4263.133 ms | 12.36% slower | 0.89x | Slower | Partitioned `order_items_p` seller aggregate; all item rows are scanned. |

## Planning time reference

| # | Benchmark query | Before planning | After planning | Plan files |
|---:|---|---:|---:|---|
| 1 | Total revenue per month | 0.440 ms | 0.973 ms | `baseline/q01_total_revenue_per_month.txt`, `optimized/q01_total_revenue_per_month.txt` |
| 2 | Orders filtered by seller and September date range | 0.258 ms | 0.374 ms | `baseline/q02_orders_filtered_by_seller_and_date.txt`, `optimized/q02_orders_filtered_by_seller_and_date.txt` |
| 3 | Order items filtered by product_id | 0.130 ms | 0.581 ms | `baseline/q03_filter_order_item_by_product_id.txt`, `optimized/q03_filter_order_item_by_product_id.txt` |
| 4 | Order with highest total_amount | 0.061 ms | 0.188 ms | `baseline/q04_order_with_highest_total_amount.txt`, `optimized/q04_order_with_highest_total_amount.txt` |
| 5 | Products with highest quantity sold | 0.473 ms | 2.201 ms | `baseline/q05_products_with_highest_quantity_sold.txt`, `optimized/q05_products_with_highest_quantity_sold.txt` |
| 6 | Orders by seller in October | 0.460 ms | 0.767 ms | `baseline/q06_orders_by_seller_in_october.txt`, `optimized/q06_orders_by_seller_in_october.txt` |
| 7 | Revenue per product per month | 0.187 ms | 0.295 ms | `baseline/q07_revenue_per_product_per_month.txt`, `optimized/q07_revenue_per_product_per_month.txt` |
| 8 | Products sold per seller | 0.356 ms | 1.028 ms | `baseline/q08_products_sold_per_seller.txt`, `optimized/q08_products_sold_per_seller.txt` |
