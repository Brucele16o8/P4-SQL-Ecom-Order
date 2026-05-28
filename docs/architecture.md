# Architecture

EcomOrderBench has five layers.

1. **Master data layer**: `brand`, `category`, `seller`, `product`, `promotion`, `promotion_product`.
   Demo master tables include `is_active`, `created_at`, and `updated_at` columns
   so historical transaction references can be preserved when master records stop
   being used for new orders.
2. **Transaction generation layer**: PostgreSQL generates `orders` and `order_items` using set-based SQL.
3. **Benchmark layer**: SQL files run `EXPLAIN (ANALYZE, BUFFERS)` for required queries.
4. **Optimization layer**: monthly range partitions and indexes.
5. **Reporting layer**: reusable SQL functions/procedures for business reports.

The project uses Faker only when local demo master data is needed. It does not use Faker to generate millions of order rows one by one.
