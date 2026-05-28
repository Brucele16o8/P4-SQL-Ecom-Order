from __future__ import annotations

import re
from pathlib import Path

from rich.console import Console

from ecom_order_bench.config import Settings
from ecom_order_bench.db import get_connection
from ecom_order_bench.paths import SQL_DIR

console = Console()

_TEMPLATE_PATTERN = re.compile(r"{{\s*([A-Z0-9_]+)\s*}}")


def render_sql_template(sql_text: str, values: dict[str, str]) -> str:
    """Replace `{{PLACEHOLDER}}` values inside SQL files."""

    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in values:
            raise KeyError(f"Missing SQL template value: {key}")
        return str(values[key])

    return _TEMPLATE_PATTERN.sub(replace, sql_text)


def read_sql_file(file_name: str, values: dict[str, str] | None = None) -> str:
    """Read a SQL file from the project `sql/` folder and render template values."""
    path = SQL_DIR / file_name
    sql_text = path.read_text(encoding="utf-8")
    return render_sql_template(sql_text, values or {})


def run_sql_file(file_name: str, settings: Settings | None = None, values: dict[str, str] | None = None) -> None:
    """Execute a SQL file against the configured PostgreSQL database."""
    resolved = settings or Settings.from_env()
    template_values = resolved.template_values() | (values or {})
    sql_text = read_sql_file(file_name, template_values)

    console.print(f"[bold cyan]Running SQL:[/bold cyan] {file_name}")
    with get_connection(resolved) as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(sql_text)
    console.print(f"[green]Finished:[/green] {file_name}")


def list_sql_files() -> list[Path]:
    """Return all SQL files in the project SQL folder."""
    return sorted(SQL_DIR.glob("*.sql"))
