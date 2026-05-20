from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parents[1]
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
BASELINE_REPORT_DIR = REPORTS_DIR / "baseline"
OPTIMIZED_REPORT_DIR = REPORTS_DIR / "optimized"
FUNCTION_REPORT_DIR = REPORTS_DIR / "functions"


def ensure_project_dirs() -> None:
    """Create output folders used by benchmark and report commands."""
    for directory in [REPORTS_DIR, BASELINE_REPORT_DIR, OPTIMIZED_REPORT_DIR, FUNCTION_REPORT_DIR]:
        directory.mkdir(parents=True, exist_ok=True)
