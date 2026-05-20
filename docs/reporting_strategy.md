# Reporting strategy

The assignment asks for dynamic reports using functions and procedures.

## Use functions when returning rows

Examples:

```sql
SELECT * FROM report_monthly_revenue('2025-08-01', '2025-11-01');
SELECT * FROM report_seller_performance('2025-08-01', '2025-11-01', NULL, NULL);
```

Functions are best when the caller expects a table result.

## Use procedures when performing actions

Example:

```sql
CALL refresh_monthly_revenue_snapshot('2025-08-01', '2025-11-01');
```

A procedure is better when the purpose is to refresh or mutate a reporting table.
