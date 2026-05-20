# Partitioning strategy

The generated transaction tables are date-based, so the project uses monthly range partitioning.

## Tables

```text
orders_p
├── orders_p_2025_08
├── orders_p_2025_09
└── orders_p_2025_10

order_items_p
├── order_items_p_2025_08
├── order_items_p_2025_09
└── order_items_p_2025_10
```

## Partition key

```text
order_date
```

## Why monthly partitioning?

The assignment date range is only three months:

```text
2025-08-01 to 2025-10-31
```

Many benchmark queries filter by date or month. Monthly partitions allow PostgreSQL to skip irrelevant partitions when a query has a date filter.

## Why load from unpartitioned tables?

To make the benchmark fair. Both baseline and optimized tables contain the same generated data.
