# Indexing strategy

Indexes are created after data is loaded into the partitioned tables.

## Required index

```sql
CREATE INDEX idx_order_items_p_product_id
ON order_items_p (product_id);
```

This supports the assignment query:

```text
Filter data in order_item by product_id
```

## Additional indexes

```sql
orders_p (seller_id, order_date)
orders_p (order_date)
order_items_p (order_date, order_id)
order_items_p (product_id, order_date)
orders_p (total_amount DESC)
```

## Why not create every possible index?

Indexes improve reads but slow down writes and consume storage. A senior data engineer creates indexes for real query patterns, not randomly.
