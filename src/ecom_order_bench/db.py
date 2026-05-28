from __future__ import annotations

from contextlib import contextmanager
from collections.abc import Iterator

import psycopg

from ecom_order_bench.config import Settings


@contextmanager
def get_connection(settings: Settings | None = None) -> Iterator[psycopg.Connection]:
    """Open a PostgreSQL connection using project settings and close it safely."""
    resolved = settings or Settings.from_env()
    try:
        conn = psycopg.connect(**resolved.get_conninfo_dict())
    except psycopg.OperationalError as exc:
        raise ConnectionError(f"Failed to connect to PostgreSQL: {resolved.get_safe_conninfo()}") from exc

    try:
        with conn:
            yield conn
    finally:
        conn.close()


def check_connection(settings: Settings | None = None) -> str:
    """Run `SELECT version()` to verify that PostgreSQL is reachable."""
    with get_connection(settings) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            row = cur.fetchone()
            return row[0] if row else "No version returned"
