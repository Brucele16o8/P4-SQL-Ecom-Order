from __future__ import annotations

import re

from rich.console import Console

from ecom_order_bench.config import Settings
from ecom_order_bench.db import get_connection
from ecom_order_bench.paths import BASELINE_REPORT_DIR, OPTIMIZED_REPORT_DIR, ensure_project_dirs
from ecom_order_bench.sql_runner import read_sql_file, render_sql_template

console = Console()
_QUERY_SPLIT_PATTERN = re.compile(r"^--\s*name:\s*(?P<name>[a-zA-Z0-9_\-]+)\s*$", re.MULTILINE)


def _split_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Split a SQL benchmark file into named EXPLAIN queries."""
    matches = list(_QUERY_SPLIT_PATTERN.finditer(sql_text))
    queries: list[tuple[str, str]] = []
    for i, match in enumerate(matches):
        name = match.group("name")
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(sql_text)
        query = sql_text[start:end].strip().rstrip(";")
        if query:
            queries.append((name, query))
    return queries


def _detect_benchmark_values(settings: Settings, use_partitioned: bool) -> dict[str, str]:
    """Find seller/product IDs that exist in the generated data for benchmarks."""
    orders_table = "orders_p" if use_partitioned else "orders"
    items_table = "order_items_p" if use_partitioned else "order_items"

    with get_connection(settings) as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT seller_id
                FROM {orders_table}
                GROUP BY seller_id
                ORDER BY COUNT(*) DESC
                LIMIT 1;
                """
            )
            seller_row = cur.fetchone()

            cur.execute(
                f"""
                SELECT product_id
                FROM {items_table}
                GROUP BY product_id
                ORDER BY COUNT(*) DESC
                LIMIT 1;
                """
            )
            product_row = cur.fetchone()

    return {
        "BENCHMARK_SELLER_ID": str(seller_row[0] if seller_row else settings.benchmark_seller_id),
        "BENCHMARK_PRODUCT_ID": str(product_row[0] if product_row else settings.benchmark_product_id),
    }


def run_benchmark_file(file_name: str, output_group: str, use_partitioned: bool = False) -> None:
    """Run named EXPLAIN queries and save each plan to a report text file."""
    ensure_project_dirs()
    settings = Settings.from_env()
    detected_values = _detect_benchmark_values(settings, use_partitioned)
    sql_text = read_sql_file(file_name, settings.template_values() | detected_values)
    queries = _split_named_queries(sql_text)

    output_dir = OPTIMIZED_REPORT_DIR if output_group == "optimized" else BASELINE_REPORT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    console.print(f"[bold cyan]Running {len(queries)} benchmark queries from {file_name}[/bold cyan]")
    with get_connection(settings) as conn:
        with conn.cursor() as cur:
            for index, (name, query) in enumerate(queries, start=1):
                console.print(f"[{index}/{len(queries)}] {name}")
                rendered_query = render_sql_template(query, settings.template_values() | detected_values)
                cur.execute(rendered_query)
                rows = cur.fetchall()
                output_path = output_dir / f"{name}.txt"
                output_path.write_text("\n".join(str(row[0]) for row in rows), encoding="utf-8")

    console.print(f"[green]Saved benchmark plans to {output_dir}[/green]")
