# EcomOrderBench

**EcomOrderBench** is a PostgreSQL-based ecommerce transaction benchmark project.
It generates millions of synthetic order records, validates relational
consistency, compares unpartitioned and partitioned query performance, and
exposes reusable SQL reporting functions.

The project was built for **Project 04 - SQL** and uses the Project 03-style
master data tables:

```text
brand
category
seller
product
promotion
promotion_product
```

The completed transaction dataset contains:

```text
orders:      2,500,000 rows by default
order_items: 7,500,000 to 10,000,000 rows at default scale
date range:  2025-08-01 to 2025-10-31
```

The exact `order_items` count changes on each generation run because every
order receives either 3 or 4 items. The source of truth for a completed run is
`reports/project04_requirements_check.md`.

## Architecture

The design separates master data, high-volume transaction generation,
optimization, benchmarking, and reporting.

```mermaid
flowchart TD
    A[Python CLI] --> B[PostgreSQL]
    C[Faker seed] --> D[Master tables]
    D --> E[Set-based SQL generator]
    E --> F[orders + order_items]
    F --> G[Validation reports]
    F --> H[Baseline EXPLAIN ANALYZE]
    F --> I[Monthly partitioned tables]
    I --> J[Indexes]
    J --> K[Optimized EXPLAIN ANALYZE]
    K --> L[Benchmark comparison]
    J --> M[Dynamic SQL report functions]
```

### Why this design

- **PostgreSQL set-based generation** is used for millions of transaction rows
  because it is much faster and more realistic than inserting row-by-row from
  Python.
- **Faker** is used only for optional demo master data where human-looking names
  are useful.
- **Unpartitioned tables** provide a baseline for query performance.
- **Monthly partitioned tables** model a common production optimization for
  date-heavy ecommerce data.
- **Indexes** are added after bulk loading to keep ingestion faster.
- **Saved EXPLAIN ANALYZE plans** make the optimization comparison auditable.
- **SQL functions and procedures** provide reusable reporting interfaces.

## Technology Stack

```text
Python 3.12+
Faker
psycopg 3
Typer CLI
PostgreSQL 17
Docker Compose
pgAdmin 4
```

## Database Connection

The completed local database runs in Docker.
The Docker Compose project is named `ecommerce-order-pipeline`. The PostgreSQL
container is named `ecommerce-order-pipeline-postgres` and uses the official
`postgres:17` image.

Use these settings in pgAdmin 4 or another PostgreSQL client:

```text
Host:     localhost
Port:     5434
Database: ecom_order_bench
User:     postgres
Password: postgres
```

The project uses port `5434` to avoid conflicts with other local PostgreSQL
containers.

## Main Tables

Baseline transaction tables:

```text
orders
order_items
```

Optimized transaction tables:

```text
orders_p
orders_p_2025_08
orders_p_2025_09
orders_p_2025_10

order_items_p
order_items_p_2025_08
order_items_p_2025_09
order_items_p_2025_10
```

The assignment names the order table as `order`, but this project uses
`orders` because `ORDER` is a SQL keyword.

## Project Files

```text
sql/                       SQL schema, generation, partitioning, indexes, reports
src/ecom_order_bench/      Python CLI and report artifact generation
docs/                      Architecture and final report notes
reports/baseline/          Baseline EXPLAIN ANALYZE outputs
reports/optimized/         Optimized EXPLAIN ANALYZE outputs
reports/functions/         Dynamic report sample outputs
reports/comparison.md      Before/after benchmark comparison
reports/validation_summary.md
reports/project04_requirements_check.md
.env.example               Example local configuration; copy to .env if needed
```

## How To Run

Install dependencies and start PostgreSQL:

```bash
uv sync --dev
docker compose up -d
```

Optional local configuration:

```bash
cp .env.example .env
```

The real `.env` file is ignored by Git because it can contain local passwords
or host-specific settings. The tracked `.env.example` file documents the
supported variables.

Check the connection:

```bash
uv run ecom-order-bench check-connection
```

If the database is empty, create and seed demo master data:

```bash
uv run ecom-order-bench create-demo-master
uv run ecom-order-bench seed-demo-master
```

If you are using existing Project 3 master tables, run `check-existing` once
before generating transactions. It verifies row counts and adds missing
`is_active`/audit columns required by the Project 4 generator.

Run the full Project 04 workflow:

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

The application default and `.env.example` use:

```text
TARGET_ORDERS=2500000
ORDER_START_DATE=2025-08-01
ORDER_END_DATE=2025-11-01
DB_SSLMODE=prefer
```

For a quick smoke test, temporarily lower `TARGET_ORDERS` in your local `.env`.
For final submission, keep it between `2500000` and `3000000`.

The project does **not** disable SSL with `ssl=False`. For the local Docker
database, `DB_SSLMODE=prefer` is fine because the connection stays on
`localhost`. For a remote database, set `DB_SSLMODE=require` or
`DB_SSLMODE=verify-full`.

## How To Check The Result

### 1. Project 04 pass/fail checklist

Open:

```text
reports/project04_requirements_check.md
```

This file checks:

- order volume between 2.5M and 3M
- each order has 3 to 4 items
- product seller matches order seller
- order totals match item subtotals
- order item dates match parent order dates
- order dates are within August 1, 2025 to October 31, 2025
- monthly partitions exist
- partitioned tables contain the same row counts
- `product_id` index exists on partitioned `order_items`
- 8 baseline and 8 optimized plan files exist
- report functions and procedure exist

### 2. Validation summary

Open:

```text
reports/validation_summary.md
```

This shows row counts, item counts per order, data quality checks, date range,
and status distribution.

### 3. Benchmark comparison

Open:

```text
reports/comparison.md
```

This compares baseline and optimized `EXPLAIN ANALYZE` execution times for the
8 required queries.

Raw execution plans are saved here:

```text
reports/baseline/
reports/optimized/
```

### 4. Dynamic report samples

Open:

```text
reports/functions/report_samples.md
```

This contains sample outputs from the monthly revenue, daily revenue, seller
performance, top products per brand, and order status summary reports.

## How To Check In pgAdmin 4

pgAdmin 4 is a popular free GUI for PostgreSQL. To inspect this project:

1. Open pgAdmin 4.
2. Right-click **Servers**.
3. Select **Register > Server**.
4. In the **General** tab, set **Name** to `ecommerce-order-pipeline`.
5. In the **Connection** tab, use:

```text
Host name/address: localhost
Port:              5434
Maintenance DB:    ecom_order_bench
Username:          postgres
Password:          postgres
```

After connecting, expand:

```text
Servers
  ecommerce-order-pipeline
    Databases
      ecom_order_bench
        Schemas
          public
            Tables
```

To run SQL checks, right-click `ecom_order_bench`, choose **Query Tool**, and
run the queries below.

## How To Check In DataGrip

DataGrip is another common PostgreSQL client, especially for JetBrains users.
To inspect this project:

1. Open DataGrip.
2. Click **+**.
3. Select **Data Source > PostgreSQL**.
4. Use these connection settings:

```text
Host:     localhost
Port:     5434
Database: ecom_order_bench
User:     postgres
Password: postgres
```

5. Click **Test Connection**.
6. If DataGrip asks to download the PostgreSQL driver, allow it.
7. Click **OK**.

After connecting, expand:

```text
ecom_order_bench
  public
    tables
```

Open a query console for `ecom_order_bench` and run the same checks below.

Useful checks:

```sql
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_items;
SELECT COUNT(*) FROM orders_p;
SELECT COUNT(*) FROM order_items_p;
```

Expected:

```text
orders:        2500000 by default
order_items:   between 7500000 and 10000000 at default scale
orders_p:      should match orders
order_items_p: should match order_items
```

The exact `order_items` and `order_items_p` counts change on each run because
each order receives either 3 or 4 items.

Check date range:

```sql
SELECT MIN(order_date), MAX(order_date)
FROM orders;
```

Check item count per order:

```sql
SELECT item_count, COUNT(*) AS total_orders
FROM (
    SELECT order_id, COUNT(*) AS item_count
    FROM order_items
    GROUP BY order_id
) x
GROUP BY item_count
ORDER BY item_count;
```

Check totals:

```sql
SELECT COUNT(*) AS wrong_total_orders
FROM orders o
JOIN (
    SELECT order_id, SUM(subtotal)::NUMERIC(12,2) AS calculated_total
    FROM order_items
    GROUP BY order_id
) x ON x.order_id = o.order_id
WHERE o.total_amount <> x.calculated_total;
```

Expected result:

```text
wrong_total_orders = 0
```

Check order item dates:

```sql
SELECT COUNT(*) AS wrong_order_item_dates
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE oi.order_date <> o.order_date;
```

Expected result:

```text
wrong_order_item_dates = 0
```

Check seller consistency:

```sql
SELECT COUNT(*) AS wrong_seller_items
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN product p ON p.product_id = oi.product_id
WHERE p.seller_id <> o.seller_id;
```

Expected result:

```text
wrong_seller_items = 0
```

Run report functions:

```sql
SELECT *
FROM report_monthly_revenue('2025-08-01', '2025-11-01');

SELECT *
FROM report_seller_performance('2025-08-01', '2025-11-01', NULL, NULL)
LIMIT 20;

SELECT *
FROM report_order_status_summary('2025-08-01', '2025-11-01', NULL, NULL);
```

## Required Benchmark Queries

The project includes before/after benchmark SQL for:

1. Total revenue per month
2. Orders filtered by seller and date
3. Filter `order_items` by `product_id`
4. Find order with highest `total_amount`
5. List products with highest quantity sold
6. Orders by seller in October
7. Revenue per product per month
8. Products sold per seller

SQL files:

```text
sql/05_baseline_queries.sql
sql/09_optimized_queries.sql
```

## Reporting Layer

Dynamic reports are implemented in:

```text
sql/10_report_functions.sql
```

Available reports:

```text
report_monthly_revenue(start_date, end_date)
report_daily_revenue(start_date, end_date, product_ids)
report_seller_performance(start_date, end_date, category_id, brand_id)
report_top_products_per_brand(start_date, end_date, seller_ids, limit_per_brand)
report_order_status_summary(start_date, end_date, seller_ids, category_ids)
refresh_monthly_revenue_snapshot(start_date, end_date)
```

## Verification

Python checks:

```bash
.venv/bin/ruff check src tests
.venv/bin/pytest -q
```

Current verification:

```text
ruff:   All checks passed
pytest: 2 passed
```
