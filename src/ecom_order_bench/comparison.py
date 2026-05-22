from __future__ import annotations

from dataclasses import dataclass
import re
from pathlib import Path

from rich.console import Console

from ecom_order_bench.paths import BASELINE_REPORT_DIR, OPTIMIZED_REPORT_DIR, REPORTS_DIR, ensure_project_dirs

console = Console()

_EXECUTION_TIME_PATTERN = re.compile(r"Execution Time:\s+(?P<time_ms>[0-9.]+)\s+ms")
_PLANNING_TIME_PATTERN = re.compile(r"Planning Time:\s+(?P<time_ms>[0-9.]+)\s+ms")


@dataclass(frozen=True)
class BenchmarkDescription:
    number: int
    title: str
    optimization_evidence: str


@dataclass(frozen=True)
class BenchmarkResult:
    name: str
    description: BenchmarkDescription
    baseline_execution_ms: float | None
    optimized_execution_ms: float | None
    baseline_planning_ms: float | None
    optimized_planning_ms: float | None
    baseline_file: Path
    optimized_file: Path | None


_BENCHMARK_DESCRIPTIONS = {
    "q01_total_revenue_per_month": BenchmarkDescription(
        1,
        "Total revenue per month",
        "Monthly partitions on `orders_p`; no selective filter, so all partitions are scanned.",
    ),
    "q02_orders_filtered_by_seller_and_date": BenchmarkDescription(
        2,
        "Orders filtered by seller and September date range",
        "September partition pruning plus `orders_p(seller_id, order_date)` index scan.",
    ),
    "q03_filter_order_item_by_product_id": BenchmarkDescription(
        3,
        "Order items filtered by product_id",
        "Per-partition `order_items_p(product_id)` index scans; no date filter, so all partitions are checked.",
    ),
    "q04_order_with_highest_total_amount": BenchmarkDescription(
        4,
        "Order with highest total_amount",
        "`orders_p(total_amount DESC)` index scans with `LIMIT 1`.",
    ),
    "q05_products_with_highest_quantity_sold": BenchmarkDescription(
        5,
        "Products with highest quantity sold",
        "Partitioned `order_items_p` aggregate; no selective filter, so all item rows are scanned.",
    ),
    "q06_orders_by_seller_in_october": BenchmarkDescription(
        6,
        "Orders by seller in October",
        "October partition pruning on `orders_p_2025_10`.",
    ),
    "q07_revenue_per_product_per_month": BenchmarkDescription(
        7,
        "Revenue per product per month",
        "Partitioned `order_items_p` monthly aggregate; all item rows are scanned.",
    ),
    "q08_products_sold_per_seller": BenchmarkDescription(
        8,
        "Products sold per seller",
        "Partitioned `order_items_p` seller aggregate; all item rows are scanned.",
    ),
}


def _extract_plan_metric(path: Path | None, pattern: re.Pattern[str]) -> float | None:
    """Extract a timing metric from a saved PostgreSQL EXPLAIN ANALYZE plan."""
    if path is None or not path.exists():
        return None
    match = pattern.search(path.read_text(encoding="utf-8"))
    return float(match.group("time_ms")) if match else None


def _format_ms(value: float | None) -> str:
    """Format a timing value for markdown output."""
    return f"{value:.3f} ms" if value is not None else "MISSING"


def _speedup(baseline_ms: float | None, optimized_ms: float | None) -> str:
    """Return optimized speedup when both values are available."""
    if baseline_ms is None or optimized_ms is None or optimized_ms == 0:
        return "N/A"
    return f"{baseline_ms / optimized_ms:.2f}x"


def _change_label(baseline_ms: float | None, optimized_ms: float | None) -> str:
    """Describe the execution-time change after partitioning and indexing."""
    if baseline_ms is None or optimized_ms is None or baseline_ms == 0:
        return "N/A"
    change_pct = ((baseline_ms - optimized_ms) / baseline_ms) * 100
    if change_pct > 0:
        return f"{change_pct:.2f}% faster"
    if change_pct < 0:
        return f"{abs(change_pct):.2f}% slower"
    return "No change"


def _result_label(baseline_ms: float | None, optimized_ms: float | None) -> str:
    """Classify whether the optimized version was faster or slower."""
    if baseline_ms is None or optimized_ms is None:
        return "N/A"
    if optimized_ms < baseline_ms:
        return "Faster"
    if optimized_ms > baseline_ms:
        return "Slower"
    return "Same"


def _description_for(name: str, fallback_number: int) -> BenchmarkDescription:
    return _BENCHMARK_DESCRIPTIONS.get(
        name,
        BenchmarkDescription(fallback_number, name, "Saved baseline and optimized plan files."),
    )


def _best_speedup(results: list[BenchmarkResult]) -> BenchmarkResult | None:
    complete = [
        result
        for result in results
        if result.baseline_execution_ms is not None
        and result.optimized_execution_ms is not None
        and result.optimized_execution_ms > 0
    ]
    return max(
        complete,
        key=lambda result: result.baseline_execution_ms / result.optimized_execution_ms,
        default=None,
    )


def build_comparison_markdown() -> Path:
    """Create a markdown comparison from saved benchmark plan files."""
    ensure_project_dirs()
    baseline_files = sorted(BASELINE_REPORT_DIR.glob("*.txt"))
    optimized_files = sorted(OPTIMIZED_REPORT_DIR.glob("*.txt"))
    optimized_by_name = {path.name: path for path in optimized_files}
    results: list[BenchmarkResult] = []

    for index, baseline in enumerate(baseline_files, start=1):
        optimized = optimized_by_name.get(baseline.name)
        results.append(
            BenchmarkResult(
                baseline.stem,
                _description_for(baseline.stem, index),
                _extract_plan_metric(baseline, _EXECUTION_TIME_PATTERN),
                _extract_plan_metric(optimized, _EXECUTION_TIME_PATTERN),
                _extract_plan_metric(baseline, _PLANNING_TIME_PATTERN),
                _extract_plan_metric(optimized, _PLANNING_TIME_PATTERN),
                baseline,
                optimized,
            )
        )

    measured_results = [
        result
        for result in results
        if result.baseline_execution_ms is not None and result.optimized_execution_ms is not None
    ]
    faster_count = sum(
        result.optimized_execution_ms < result.baseline_execution_ms for result in measured_results
    )
    slower_count = sum(
        result.optimized_execution_ms > result.baseline_execution_ms for result in measured_results
    )
    same_count = len(measured_results) - faster_count - slower_count
    best = _best_speedup(results)

    lines = [
        "# Partition and index performance report",
        "",
        "Generated from saved `EXPLAIN (ANALYZE, BUFFERS)` output files.",
        "The baseline uses unpartitioned `orders` and `order_items`; the optimized run uses "
        "monthly partitioned `orders_p` and `order_items_p` with indexes.",
        "",
        "## Summary",
        "",
        "| Metric | Result |",
        "|---|---:|",
        f"| Benchmark queries compared | {len(measured_results)} |",
        f"| Faster after partition + indexes | {faster_count} |",
        f"| Slower after partition + indexes | {slower_count} |",
        f"| Same execution time | {same_count} |",
        (
            f"| Best improvement | Query {best.description.number}: "
            f"{best.description.title} ({_speedup(best.baseline_execution_ms, best.optimized_execution_ms)}) |"
            if best
            else "| Best improvement | N/A |"
        ),
        "",
        "## Before and after table",
        "",
        "| # | Benchmark query | Before: unpartitioned execution | After: partitioned + indexed execution | Change | Speedup | Result | Optimization evidence |",
        "|---:|---|---:|---:|---:|---:|---|---|",
    ]

    for result in results:
        lines.append(
            f"| {result.description.number} | {result.description.title} | "
            f"{_format_ms(result.baseline_execution_ms)} | "
            f"{_format_ms(result.optimized_execution_ms)} | "
            f"{_change_label(result.baseline_execution_ms, result.optimized_execution_ms)} | "
            f"{_speedup(result.baseline_execution_ms, result.optimized_execution_ms)} | "
            f"{_result_label(result.baseline_execution_ms, result.optimized_execution_ms)} | "
            f"{result.description.optimization_evidence} |"
        )

    lines.extend(
        [
            "",
            "## Planning time reference",
            "",
            "| # | Benchmark query | Before planning | After planning | Plan files |",
            "|---:|---|---:|---:|---|",
        ]
    )

    for result in results:
        optimized_name = result.optimized_file.name if result.optimized_file else "MISSING"
        lines.append(
            f"| {result.description.number} | {result.description.title} | "
            f"{_format_ms(result.baseline_planning_ms)} | "
            f"{_format_ms(result.optimized_planning_ms)} | "
            f"`baseline/{result.baseline_file.name}`, `optimized/{optimized_name}` |"
        )

    if not baseline_files:
        lines.append("| MISSING | MISSING | MISSING | MISSING | Run `benchmark-baseline` first. |")

    output_path = REPORTS_DIR / "comparison.md"
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console.print(f"[green]Created comparison report:[/green] {output_path}")
    return output_path
