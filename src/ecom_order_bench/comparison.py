from __future__ import annotations

import re
from pathlib import Path

from rich.console import Console

from ecom_order_bench.paths import BASELINE_REPORT_DIR, OPTIMIZED_REPORT_DIR, REPORTS_DIR, ensure_project_dirs

console = Console()

_EXECUTION_TIME_PATTERN = re.compile(r"Execution Time:\s+(?P<time_ms>[0-9.]+)\s+ms")
_PLANNING_TIME_PATTERN = re.compile(r"Planning Time:\s+(?P<time_ms>[0-9.]+)\s+ms")


def _extract_plan_metric(path: Path | None, pattern: re.Pattern[str]) -> str:
    """Extract a timing metric from a saved PostgreSQL EXPLAIN ANALYZE plan."""
    if path is None or not path.exists():
        return "MISSING"
    match = pattern.search(path.read_text(encoding="utf-8"))
    return f"{float(match.group('time_ms')):.3f} ms" if match else "NOT FOUND"


def _speedup(baseline_ms: str, optimized_ms: str) -> str:
    """Return optimized speedup when both values are available."""
    try:
        baseline = float(baseline_ms.removesuffix(" ms"))
        optimized = float(optimized_ms.removesuffix(" ms"))
    except ValueError:
        return "N/A"
    if optimized == 0:
        return "N/A"
    return f"{baseline / optimized:.2f}x"


def build_comparison_markdown() -> Path:
    """Create a markdown comparison from saved benchmark plan files."""
    ensure_project_dirs()
    baseline_files = sorted(BASELINE_REPORT_DIR.glob("*.txt"))
    optimized_files = sorted(OPTIMIZED_REPORT_DIR.glob("*.txt"))
    optimized_by_name = {path.name: path for path in optimized_files}

    lines = [
        "# Benchmark comparison",
        "",
        "Generated from saved `EXPLAIN (ANALYZE, BUFFERS)` output files.",
        "",
        "| Query | Baseline execution | Optimized execution | Speedup | Baseline planning | Optimized planning | Plan files |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]

    for baseline in baseline_files:
        optimized = optimized_by_name.get(baseline.name)
        baseline_execution = _extract_plan_metric(baseline, _EXECUTION_TIME_PATTERN)
        optimized_execution = _extract_plan_metric(optimized, _EXECUTION_TIME_PATTERN)
        baseline_planning = _extract_plan_metric(baseline, _PLANNING_TIME_PATTERN)
        optimized_planning = _extract_plan_metric(optimized, _PLANNING_TIME_PATTERN)
        lines.append(
            f"| {baseline.stem} | {baseline_execution} | {optimized_execution} | "
            f"{_speedup(baseline_execution, optimized_execution)} | {baseline_planning} | "
            f"{optimized_planning} | `baseline/{baseline.name}`, "
            f"`optimized/{optimized.name if optimized else 'MISSING'}` |"
        )

    if not baseline_files:
        lines.append("| MISSING | MISSING | MISSING | N/A | MISSING | MISSING | Run `benchmark-baseline` first. |")

    output_path = REPORTS_DIR / "comparison.md"
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console.print(f"[green]Created comparison report:[/green] {output_path}")
    return output_path
