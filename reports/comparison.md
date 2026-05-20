# Benchmark comparison

Generated from saved `EXPLAIN (ANALYZE, BUFFERS)` output files.

| Query | Baseline execution | Optimized execution | Speedup | Baseline planning | Optimized planning | Plan files |
|---|---:|---:|---:|---:|---:|---|
| q01_total_revenue_per_month | 1050.142 ms | 1121.002 ms | 0.94x | 0.335 ms | 2.118 ms | `baseline/q01_total_revenue_per_month.txt`, `optimized/q01_total_revenue_per_month.txt` |
| q02_orders_filtered_by_seller_and_date | 59.717 ms | 52.607 ms | 1.14x | 0.184 ms | 0.433 ms | `baseline/q02_orders_filtered_by_seller_and_date.txt`, `optimized/q02_orders_filtered_by_seller_and_date.txt` |
| q03_filter_order_item_by_product_id | 300.319 ms | 219.935 ms | 1.37x | 0.120 ms | 0.787 ms | `baseline/q03_filter_order_item_by_product_id.txt`, `optimized/q03_filter_order_item_by_product_id.txt` |
| q04_order_with_highest_total_amount | 165.236 ms | 0.121 ms | 1365.59x | 0.079 ms | 0.113 ms | `baseline/q04_order_with_highest_total_amount.txt`, `optimized/q04_order_with_highest_total_amount.txt` |
| q05_products_with_highest_quantity_sold | 943.064 ms | 1216.095 ms | 0.78x | 0.634 ms | 0.345 ms | `baseline/q05_products_with_highest_quantity_sold.txt`, `optimized/q05_products_with_highest_quantity_sold.txt` |
| q06_orders_by_seller_in_october | 141.081 ms | 200.295 ms | 0.70x | 0.222 ms | 6.294 ms | `baseline/q06_orders_by_seller_in_october.txt`, `optimized/q06_orders_by_seller_in_october.txt` |
| q07_revenue_per_product_per_month | 2191.584 ms | 2872.835 ms | 0.76x | 0.141 ms | 0.267 ms | `baseline/q07_revenue_per_product_per_month.txt`, `optimized/q07_revenue_per_product_per_month.txt` |
| q08_products_sold_per_seller | 3179.932 ms | 3325.074 ms | 0.96x | 0.204 ms | 0.300 ms | `baseline/q08_products_sold_per_seller.txt`, `optimized/q08_products_sold_per_seller.txt` |
