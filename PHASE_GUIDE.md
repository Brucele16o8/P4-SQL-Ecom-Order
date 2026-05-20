# Phase 09 — Final comprehensive project

## What was added

```text
src/ecom_order_bench/comparison.py
docs/final_report.md
```

## What this final phase gives you

This is the full project:

```text
optional Faker master-data seed
PostgreSQL large order generation
validation
baseline benchmark
partitioned tables
indexes
optimized benchmark
report functions/procedure
comparison report
```

## Commands for local demo

```bash
uv run ecom-order-bench full-local-demo
```

## Recommended real assignment workflow

If your teacher gives you existing master data, do not run Faker. Use:

```bash
uv run ecom-order-bench check-existing
uv run ecom-order-bench create-unpartitioned
uv run ecom-order-bench generate-orders
uv run ecom-order-bench generate-items
uv run ecom-order-bench validate
uv run ecom-order-bench validation-report
uv run ecom-order-bench benchmark-baseline
uv run ecom-order-bench create-partitioned
uv run ecom-order-bench load-partitioned
uv run ecom-order-bench create-indexes
uv run ecom-order-bench benchmark-optimized
uv run ecom-order-bench create-reports
uv run ecom-order-bench compare
uv run ecom-order-bench report-samples
```

If your local database is empty, use Faker first:

```bash
uv run ecom-order-bench create-demo-master
uv run ecom-order-bench seed-demo-master
```

## Full scale

The checked-in default is assignment scale:

```env
TARGET_ORDERS=2500000
```

For a smoke test, temporarily lower this value in your local `.env`, validate
the workflow, then restore `TARGET_ORDERS=2500000` and rerun generation and
benchmarks for the final submission.
