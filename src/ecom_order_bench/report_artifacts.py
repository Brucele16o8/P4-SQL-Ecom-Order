from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from rich.console import Console

from ecom_order_bench.config import Settings
from ecom_order_bench.db import get_connection
from ecom_order_bench.paths import FUNCTION_REPORT_DIR, REPORTS_DIR, ensure_project_dirs

console = Console()


def _format_value(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return f"{value:,.2f}"
    return str(value)


def _markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_format_value(value) for value in row) + " |")
    return "\n".join(lines)


def write_validation_summary(settings: Settings | None = None) -> Path:
    """Save generated-data validation checks as a markdown artifact."""
    ensure_project_dirs()
    resolved = settings or Settings.from_env()
    output_path = REPORTS_DIR / "validation_summary.md"

    queries = [
        (
            "Row Counts",
            ["table_name", "row_count"],
            """
            WITH row_counts AS (
                SELECT 1 AS sort_order, 'orders'::TEXT AS table_name, COUNT(*) AS row_count
                FROM orders
                UNION ALL
                SELECT 2, 'order_items'::TEXT, COUNT(*)
                FROM order_items
                UNION ALL
                SELECT 3, 'orders_p'::TEXT, COUNT(*)
                FROM orders_p
                UNION ALL
                SELECT 4, 'order_items_p'::TEXT, COUNT(*)
                FROM order_items_p
            )
            SELECT table_name, row_count
            FROM row_counts
            ORDER BY sort_order;
            """,
        ),
        (
            "Items Per Order",
            ["item_count", "total_orders"],
            """
            SELECT item_count, COUNT(*) AS total_orders
            FROM (
                SELECT order_id, COUNT(*) AS item_count
                FROM order_items
                GROUP BY order_id
            ) x
            GROUP BY item_count
            ORDER BY item_count;
            """,
        ),
        (
            "Data Quality Checks",
            ["check_name", "failed_rows"],
            """
            SELECT 'wrong_total_orders' AS check_name, COUNT(*) AS failed_rows
            FROM orders o
            JOIN (
                SELECT order_id, SUM(subtotal)::NUMERIC(12,2) AS calculated_total
                FROM order_items
                GROUP BY order_id
            ) x ON x.order_id = o.order_id
            WHERE o.total_amount <> x.calculated_total
            UNION ALL
            SELECT 'wrong_seller_items', COUNT(*)
            FROM order_items oi
            JOIN orders o ON o.order_id = oi.order_id
            JOIN product p ON p.product_id = oi.product_id
            WHERE p.seller_id <> o.seller_id
            UNION ALL
            SELECT 'wrong_order_item_dates', COUNT(*)
            FROM order_items oi
            JOIN orders o ON o.order_id = oi.order_id
            WHERE oi.order_date <> o.order_date;
            """,
        ),
        (
            "Date Range",
            ["min_order_date", "max_order_date"],
            """
            SELECT MIN(order_date) AS min_order_date, MAX(order_date) AS max_order_date
            FROM orders;
            """,
        ),
        (
            "Status Distribution",
            ["status", "total_orders", "percentage"],
            """
            SELECT
                status,
                COUNT(*) AS total_orders,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
            FROM orders
            GROUP BY status
            ORDER BY total_orders DESC;
            """,
        ),
    ]

    generated_at = datetime.now().isoformat(timespec="seconds")
    lines = ["# Validation summary", "", f"Generated at: `{generated_at}`", ""]
    with get_connection(resolved) as conn:
        with conn.cursor() as cur:
            for title, headers, sql in queries:
                cur.execute(sql)
                rows = cur.fetchall()
                lines.extend([f"## {title}", "", _markdown_table(headers, rows), ""])

    output_path.write_text("\n".join(lines), encoding="utf-8")
    console.print(f"[green]Saved validation summary:[/green] {output_path}")
    return output_path


def write_report_samples(settings: Settings | None = None) -> Path:
    """Save representative dynamic report outputs as markdown artifacts."""
    ensure_project_dirs()
    FUNCTION_REPORT_DIR.mkdir(parents=True, exist_ok=True)
    resolved = settings or Settings.from_env()
    output_path = FUNCTION_REPORT_DIR / "report_samples.md"

    queries = [
        (
            "Monthly Revenue Report",
            ["month", "total_orders", "total_quantity", "total_revenue"],
            (
                "SELECT * FROM report_monthly_revenue("
                f"'{resolved.order_start_date}', '{resolved.order_end_date}');"
            ),
        ),
        (
            "Daily Revenue Report",
            ["date", "total_orders", "total_quantity", "total_revenue"],
            (
                "SELECT * "
                f"FROM report_daily_revenue('{resolved.order_start_date}', "
                f"'{resolved.order_end_date}', NULL) "
                "LIMIT 20;"
            ),
        ),
        (
            "Seller Performance Report",
            ["seller_id", "seller_name", "total_orders", "total_quantity", "total_revenue"],
            (
                "SELECT * "
                f"FROM report_seller_performance('{resolved.order_start_date}', "
                f"'{resolved.order_end_date}', NULL, NULL) "
                "LIMIT 20;"
            ),
        ),
        (
            "Top Products Per Brand",
            ["brand_id", "brand_name", "product_id", "product_name", "total_quantity", "total_revenue"],
            (
                "SELECT * "
                f"FROM report_top_products_per_brand('{resolved.order_start_date}', "
                f"'{resolved.order_end_date}', NULL, 3) "
                "LIMIT 30;"
            ),
        ),
        (
            "Order Status Summary",
            ["status", "total_orders", "total_revenue"],
            (
                "SELECT * FROM report_order_status_summary("
                f"'{resolved.order_start_date}', '{resolved.order_end_date}', NULL, NULL);"
            ),
        ),
    ]

    lines = ["# Dynamic report samples", ""]
    with get_connection(resolved) as conn:
        with conn.cursor() as cur:
            for title, headers, sql in queries:
                cur.execute(sql)
                rows = cur.fetchall()
                lines.extend([f"## {title}", "", _markdown_table(headers, rows), ""])

    output_path.write_text("\n".join(lines), encoding="utf-8")
    console.print(f"[green]Saved report samples:[/green] {output_path}")
    return output_path


def _fetch_one(cur, sql: str) -> tuple:
    cur.execute(sql)
    row = cur.fetchone()
    if row is None:
        raise RuntimeError("Expected one row, got none")
    return row


def write_project04_requirements_check(settings: Settings | None = None) -> Path:
    """Save a pass/fail checklist for the Project 04 requirements."""
    ensure_project_dirs()
    resolved = settings or Settings.from_env()
    output_path = REPORTS_DIR / "project04_requirements_check.md"

    expected_start = datetime.fromisoformat(resolved.order_start_date)
    expected_end_exclusive = datetime.fromisoformat(resolved.order_end_date)

    with get_connection(resolved) as conn:
        with conn.cursor() as cur:
            orders_count = _fetch_one(cur, "SELECT COUNT(*) FROM orders;")[0]
            items_count = _fetch_one(cur, "SELECT COUNT(*) FROM order_items;")[0]
            partitioned_orders_count = _fetch_one(cur, "SELECT COUNT(*) FROM orders_p;")[0]
            partitioned_items_count = _fetch_one(cur, "SELECT COUNT(*) FROM order_items_p;")[0]
            min_date, max_date = _fetch_one(
                cur,
                """
                SELECT MIN(order_date), MAX(order_date)
                FROM orders;
                """,
            )
            min_item_count, max_item_count = _fetch_one(
                cur,
                """
                SELECT MIN(item_count), MAX(item_count)
                FROM (
                    SELECT order_id, COUNT(*) AS item_count
                    FROM order_items
                    GROUP BY order_id
                ) x;
                """,
            )
            wrong_seller_items = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                JOIN product p ON p.product_id = oi.product_id
                WHERE p.seller_id <> o.seller_id;
                """,
            )[0]
            wrong_total_orders = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM orders o
                JOIN (
                    SELECT order_id, SUM(subtotal)::NUMERIC(12,2) AS calculated_total
                    FROM order_items
                    GROUP BY order_id
                ) x ON x.order_id = o.order_id
                WHERE o.total_amount <> x.calculated_total;
                """,
            )[0]
            wrong_order_item_dates = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                WHERE oi.order_date <> o.order_date;
                """,
            )[0]
            partition_summary = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM pg_class c
                JOIN pg_inherits i ON i.inhrelid = c.oid
                JOIN pg_class parent ON parent.oid = i.inhparent
                WHERE parent.relname IN ('orders_p', 'order_items_p')
                  AND c.relname IN (
                    'orders_p_2025_08',
                    'orders_p_2025_09',
                    'orders_p_2025_10',
                    'order_items_p_2025_08',
                    'order_items_p_2025_09',
                    'order_items_p_2025_10'
                  );
                """,
            )[0]
            product_index_exists = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM pg_indexes
                WHERE schemaname = 'public'
                  AND tablename LIKE 'order_items_p%'
                  AND indexdef ILIKE '%product_id%';
                """,
            )[0]
            baseline_plan_count = len(list((REPORTS_DIR / "baseline").glob("q*.txt")))
            optimized_plan_count = len(list((REPORTS_DIR / "optimized").glob("q*.txt")))
            report_function_count = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM pg_proc
                WHERE proname IN (
                    'report_monthly_revenue',
                    'report_daily_revenue',
                    'report_seller_performance',
                    'report_top_products_per_brand',
                    'report_order_status_summary'
                );
                """,
            )[0]
            snapshot_procedure_count = _fetch_one(
                cur,
                """
                SELECT COUNT(*)
                FROM pg_proc
                WHERE proname = 'refresh_monthly_revenue_snapshot';
                """,
            )[0]

    comparison_path = REPORTS_DIR / "comparison.md"
    comparison_text = comparison_path.read_text(encoding="utf-8") if comparison_path.exists() else ""
    comparison_report_complete = (
        comparison_path.exists()
        and "Benchmark queries compared | 8" in comparison_text
        and "## Before and after table" in comparison_text
        and "MISSING" not in comparison_text
    )

    checks = [
        (
            "Orders volume is between 2.5M and 3M",
            "2,500,000 <= orders <= 3,000,000",
            f"{orders_count:,}",
            2_500_000 <= orders_count <= 3_000_000,
        ),
        (
            "Order items generated",
            "3 to 4 items per order",
            f"{items_count:,} rows; item count range {min_item_count}-{max_item_count}",
            min_item_count == 3 and max_item_count == 4 and items_count >= orders_count * 3,
        ),
        (
            "Products belong to the same seller as the order",
            "0 mismatched seller rows",
            f"{wrong_seller_items:,}",
            wrong_seller_items == 0,
        ),
        (
            "Order total equals sum of order item subtotals",
            "0 incorrect totals",
            f"{wrong_total_orders:,}",
            wrong_total_orders == 0,
        ),
        (
            "Order item dates match parent order dates",
            "0 mismatched order item dates",
            f"{wrong_order_item_dates:,}",
            wrong_order_item_dates == 0,
        ),
        (
            "Order dates are in the required range",
            f"{resolved.order_start_date} <= order_date < {resolved.order_end_date}",
            f"{min_date} to {max_date}",
            expected_start <= min_date and max_date < expected_end_exclusive,
        ),
        (
            "Monthly partitions exist",
            "6 expected partitions for orders and order_items",
            f"{partition_summary} partitions found",
            partition_summary == 6,
        ),
        (
            "Partitioned tables contain the same data volume",
            "orders/orders_p and order_items/order_items_p match",
            (
                f"orders_p={partitioned_orders_count:,}; "
                f"order_items_p={partitioned_items_count:,}"
            ),
            partitioned_orders_count == orders_count and partitioned_items_count == items_count,
        ),
        (
            "order_items product_id index exists",
            "At least one product_id index on partitioned order_items",
            f"{product_index_exists} matching indexes",
            product_index_exists > 0,
        ),
        (
            "Required benchmark plans saved",
            "8 baseline and 8 optimized plan files",
            f"baseline={baseline_plan_count}; optimized={optimized_plan_count}",
            baseline_plan_count == 8 and optimized_plan_count == 8,
        ),
        (
            "Comparison report generated",
            "reports/comparison.md contains 8 complete before/after rows",
            "complete" if comparison_report_complete else "missing or incomplete",
            comparison_report_complete,
        ),
        (
            "Dynamic report functions/procedure exist",
            "5 functions and 1 procedure",
            f"functions={report_function_count}; procedures={snapshot_procedure_count}",
            report_function_count == 5 and snapshot_procedure_count == 1,
        ),
    ]

    rows = [
        (name, expected, actual, "PASS" if passed else "FAIL")
        for name, expected, actual, passed in checks
    ]
    generated_at = datetime.now().isoformat(timespec="seconds")
    lines = [
        "# Project 04 requirements check",
        "",
        f"Generated at: `{generated_at}`",
        "",
        _markdown_table(["requirement", "expected", "actual", "status"], rows),
        "",
        "## DataGrip connection",
        "",
        _markdown_table(
            ["field", "value"],
            [
                ("Host", resolved.db_host),
                ("Port", resolved.db_port),
                ("Database", resolved.db_name),
                ("User", resolved.db_user),
            ],
        ),
    ]
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console.print(f"[green]Saved Project 04 requirements check:[/green] {output_path}")
    return output_path
