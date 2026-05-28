# Project 04 final report

## 1. Project overview

This project generates synthetic ecommerce transactional data for two high-volume
OLTP tables, `orders` and `order_items`, using existing master data from
`brand`, `category`, `seller`, `product`, `promotion`, and `promotion_product`.

The project also benchmarks required analytical queries before and after
optimization, then adds dynamic SQL report functions for business reporting.

## 2. Data generation approach

The project used a hybrid approach:

- Faker generates optional local demo master data when the database does not
  already contain Project 03 tables.
- PostgreSQL generates high-volume transactional data with set-based SQL.
- `TARGET_ORDERS` defaults to `2,500,000`, which satisfies the Project 04
  requirement of 2.5M to 3M orders.
- Each order receives either 3 or 4 order items.
- Each order item product is selected from products owned by the same seller as
  the order.
- `order_items.subtotal` is a stored generated column calculated from quantity
  and unit price.
- `orders.total_amount` is updated from the sum of its generated item subtotals.
- `order_date` values default to the range `2025-08-01` through `2025-10-31`
  and can be configured with `ORDER_START_DATE` and `ORDER_END_DATE`.

Generated data validation is saved in `reports/validation_summary.md`.
The requirement-by-requirement pass/fail checklist is saved in
`reports/project04_requirements_check.md`.

Exact generated volume is intentionally not hardcoded in the committed report
because each run randomly chooses either 3 or 4 items per order. The generated
artifact `reports/project04_requirements_check.md` is the source of truth for
the current run.

Expected valid volume:

```text
orders:       2,500,000 to 3,000,000
order_items:  3 to 4 items per order
```

Validation result:

```text
wrong_total_orders: 0
wrong_seller_items: 0
wrong_order_item_dates: 0
```

## 3. Tables

Baseline:

```text
orders
order_items
```

Optimized:

```text
orders_p
order_items_p
```

The assignment names the order table as `order`, but this implementation uses
`orders` because `ORDER` is a SQL keyword. This avoids quoting problems and is a
normal production naming choice.

## 4. Partitioning

Monthly range partitions were created for August, September, and October 2025.

```text
orders_p_2025_08
orders_p_2025_09
orders_p_2025_10
order_items_p_2025_08
order_items_p_2025_09
order_items_p_2025_10
```

## 5. Indexing

Important indexes:

```text
order_items_p(product_id)
orders_p(seller_id, order_date)
orders_p(order_date)
order_items_p(order_date, order_id)
order_items_p(product_id, order_date)
orders_p(total_amount DESC)
```

## 6. Benchmark comparison

The project benchmarks these required queries:

1. Total revenue per month
2. Orders filtered by seller and date
3. Filter `order_items` by `product_id`
4. Find order with highest `total_amount`
5. List products with highest quantity sold
6. Orders by seller in October
7. Revenue per product per month
8. Products sold per seller

Baseline plans are saved under `reports/baseline/`.
Optimized plans are saved under `reports/optimized/`.
The before/after comparison table is generated at `reports/comparison.md` by
running:

```bash
uv run ecom-order-bench compare
```

The generated table includes the baseline execution time, optimized execution
time, percentage change, speedup, result label, and optimization evidence for
all 8 required queries.

The comparison shows the largest improvement for finding the highest-value
order because the optimized version uses `orders_p(total_amount DESC)` with
`LIMIT 1`. Selective seller/date queries also improve because PostgreSQL can
prune monthly partitions and use the seller/date index. Full-table aggregate
queries may not improve because they still need to scan all generated rows.

## 7. Report functions

The project includes dynamic business reports for revenue, sellers, products, and order status.

```text
report_monthly_revenue(start_date, end_date)
report_daily_revenue(start_date, end_date, product_ids)
report_seller_performance(start_date, end_date, category_id, brand_id)
report_top_products_per_brand(start_date, end_date, seller_ids, limit_per_brand)
report_order_status_summary(start_date, end_date, seller_ids, category_ids)
refresh_monthly_revenue_snapshot(start_date, end_date)
```

These functions select only report-relevant columns and include date/product,
seller, category, and brand filters where required.

## 8. Conclusion

The project satisfies the functional SQL requirements once the full workflow has
been run against PostgreSQL. The completed workflow for this submission was:

```bash
uv run ecom-order-bench check-existing
uv run ecom-order-bench create-unpartitioned
uv run ecom-order-bench generate-orders
uv run ecom-order-bench generate-items
uv run ecom-order-bench validate
uv run ecom-order-bench benchmark-baseline
uv run ecom-order-bench create-partitioned
uv run ecom-order-bench load-partitioned
uv run ecom-order-bench create-indexes
uv run ecom-order-bench validation-report
uv run ecom-order-bench benchmark-optimized
uv run ecom-order-bench create-reports
uv run ecom-order-bench run-report-examples
uv run ecom-order-bench compare
uv run ecom-order-bench report-samples
uv run ecom-order-bench requirements-check
```

After running the workflow, attach or present the saved `EXPLAIN ANALYZE`
outputs and `reports/comparison.md` as the evidence for optimization results.

Completed evidence files:

```text
reports/validation_summary.md
reports/project04_requirements_check.md
reports/baseline/*.txt
reports/optimized/*.txt
reports/comparison.md
reports/functions/report_samples.md
```
