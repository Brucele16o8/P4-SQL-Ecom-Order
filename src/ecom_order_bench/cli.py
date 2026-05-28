from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from ecom_order_bench.benchmark import run_benchmark_file
from ecom_order_bench.comparison import build_comparison_markdown
from ecom_order_bench.config import Settings
from ecom_order_bench.db import check_connection as db_check_connection
from ecom_order_bench.faker_seed import seed_demo_master_data
from ecom_order_bench.report_artifacts import (
    write_project04_requirements_check,
    write_report_samples,
    write_validation_summary,
)
from ecom_order_bench.sql_runner import list_sql_files, run_sql_file

app = typer.Typer(help="EcomOrderBench command line interface")
console = Console()

SMALL_FLOW_SQL_STEPS = [
    "00_check_existing_tables.sql",
    "01_create_unpartitioned_tables.sql",
    "02_generate_orders.sql",
    "03_generate_order_items.sql",
    "04_validate_data.sql",
]

DEMO_TRANSACTION_SQL_STEPS = [
    "01_create_unpartitioned_tables.sql",
    "02_generate_orders.sql",
    "03_generate_order_items.sql",
    "04_validate_data.sql",
]

PARTITION_SQL_STEPS = [
    "06_create_partitioned_tables.sql",
    "07_load_partitioned_from_unpartitioned.sql",
    "08_create_indexes.sql",
]

REPORT_SQL_STEPS = [
    "10_report_functions.sql",
    "11_report_examples.sql",
]


def _execute_workflow(settings: Settings, steps: list[str]) -> None:
    """Execute a sequence of SQL files with shared settings."""
    for step_file in steps:
        run_sql_file(step_file, settings)


@app.command()
def info() -> None:
    """Print project configuration loaded from `.env`."""
    settings = Settings.from_env()
    table = Table(title="EcomOrderBench settings")
    table.add_column("Key")
    table.add_column("Value")
    table.add_row("DB_HOST", settings.db_host)
    table.add_row("DB_PORT", str(settings.db_port))
    table.add_row("DB_NAME", settings.db_name)
    table.add_row("DB_USER", settings.db_user)
    table.add_row("TARGET_ORDERS", str(settings.target_orders))
    table.add_row("DEMO_PRODUCTS", str(settings.demo_products))
    table.add_row("FAKER_LOCALE", settings.faker_locale)
    console.print(table)


@app.command("check-connection")
def check_connection() -> None:
    """Check that PostgreSQL is reachable."""
    version = db_check_connection(Settings.from_env())
    console.print("[green]Connected to PostgreSQL[/green]")
    console.print(version)


@app.command("list-sql")
def list_sql() -> None:
    """List SQL files available in the project."""
    for file in list_sql_files():
        console.print(file.name)


@app.command("run-sql")
def run_sql(file_name: str) -> None:
    """Run one SQL file from the `sql/` folder."""
    run_sql_file(file_name, Settings.from_env())


@app.command("check-existing")
def check_existing() -> None:
    """Check required master/reference tables."""
    run_sql_file("00_check_existing_tables.sql", Settings.from_env())


@app.command("create-demo-master")
def create_demo_master() -> None:
    """Create optional local demo master tables."""
    run_sql_file("00a_create_demo_master_tables.sql", Settings.from_env())


@app.command("seed-demo-master")
def seed_demo_master() -> None:
    """Seed optional local demo master data using Faker."""
    seed_demo_master_data(Settings.from_env())


@app.command("create-unpartitioned")
def create_unpartitioned() -> None:
    """Create baseline unpartitioned orders and order_items tables."""
    run_sql_file("01_create_unpartitioned_tables.sql", Settings.from_env())


@app.command("generate-orders")
def generate_orders() -> None:
    """Generate orders using PostgreSQL set-based SQL."""
    run_sql_file("02_generate_orders.sql", Settings.from_env())


@app.command("generate-items")
def generate_items() -> None:
    """Generate order items and update order totals."""
    run_sql_file("03_generate_order_items.sql", Settings.from_env())


@app.command("validate")
def validate() -> None:
    """Run validation queries for generated transaction data."""
    run_sql_file("04_validate_data.sql", Settings.from_env())


@app.command("validation-report")
def validation_report() -> None:
    """Save generated-data validation checks to reports/validation_summary.md."""
    write_validation_summary(Settings.from_env())


@app.command("requirements-check")
def requirements_check() -> None:
    """Save a Project 04 pass/fail checklist to reports/project04_requirements_check.md."""
    write_project04_requirements_check(Settings.from_env())


@app.command("small-flow")
def small_flow() -> None:
    """Run the normal small-data flow against existing master data."""
    settings = Settings.from_env()
    _execute_workflow(settings, SMALL_FLOW_SQL_STEPS)


@app.command("demo-flow")
def demo_flow() -> None:
    """Create demo master data, generate transaction data, and validate it."""
    settings = Settings.from_env()
    run_sql_file("00a_create_demo_master_tables.sql", settings)
    seed_demo_master_data(settings)
    run_sql_file("00_check_existing_tables.sql", settings)
    _execute_workflow(settings, DEMO_TRANSACTION_SQL_STEPS)


@app.command("benchmark-baseline")
def benchmark_baseline() -> None:
    """Run the 8 required benchmark queries on unpartitioned tables."""
    run_benchmark_file("05_baseline_queries.sql", output_group="baseline", use_partitioned=False)


@app.command("create-partitioned")
def create_partitioned() -> None:
    """Create monthly partitioned orders_p and order_items_p tables."""
    run_sql_file("06_create_partitioned_tables.sql", Settings.from_env())


@app.command("load-partitioned")
def load_partitioned() -> None:
    """Load partitioned tables from unpartitioned transaction tables."""
    run_sql_file("07_load_partitioned_from_unpartitioned.sql", Settings.from_env())


@app.command("create-indexes")
def create_indexes() -> None:
    """Create indexes on the partitioned transaction tables."""
    run_sql_file("08_create_indexes.sql", Settings.from_env())


@app.command("benchmark-optimized")
def benchmark_optimized() -> None:
    """Run the 8 required benchmark queries on partitioned/indexed tables."""
    run_benchmark_file("09_optimized_queries.sql", output_group="optimized", use_partitioned=True)


@app.command("create-reports")
def create_reports() -> None:
    """Create dynamic report functions and the report snapshot procedure."""
    run_sql_file("10_report_functions.sql", Settings.from_env())


@app.command("run-report-examples")
def run_report_examples() -> None:
    """Run example report queries."""
    run_sql_file("11_report_examples.sql", Settings.from_env())


@app.command("report-samples")
def report_samples() -> None:
    """Save dynamic report sample outputs to reports/functions/report_samples.md."""
    write_report_samples(Settings.from_env())


@app.command("compare")
def compare() -> None:
    """Create a markdown report for before/after benchmark comparison."""
    build_comparison_markdown()


@app.command("full-local-demo")
def full_local_demo() -> None:
    """Run the full local demo from empty DB to reports using current .env volume."""
    settings = Settings.from_env()
    run_sql_file("00a_create_demo_master_tables.sql", settings)
    seed_demo_master_data(settings)
    run_sql_file("00_check_existing_tables.sql", settings)
    _execute_workflow(settings, DEMO_TRANSACTION_SQL_STEPS)
    run_benchmark_file("05_baseline_queries.sql", output_group="baseline", use_partitioned=False)
    _execute_workflow(settings, PARTITION_SQL_STEPS)
    write_validation_summary(settings)
    run_benchmark_file("09_optimized_queries.sql", output_group="optimized", use_partitioned=True)
    _execute_workflow(settings, REPORT_SQL_STEPS)
    write_report_samples(settings)
    build_comparison_markdown()
    write_project04_requirements_check(settings)


def main() -> None:
    """Typer entry point used by the `ecom-order-bench` console script."""
    app()


if __name__ == "__main__":
    main()
