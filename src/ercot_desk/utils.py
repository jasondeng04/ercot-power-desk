"""Helpers the notebooks use. Provided: you don't need to edit this file."""

import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from ercot_desk import config


def run_tests(*targets: str, k: str | None = None, strict: bool = False) -> bool:
    """Run pytest on files in tests/ and print the result.

        run_tests()                                       # every test
        run_tests("test_load_data.py")                    # one file
        run_tests("test_battery.py::test_toy_day")        # one test
        run_tests("test_battery.py", k="not fixed")       # a file, minus tests whose name contains "fixed"

    Functions you haven't written yet show up as "skipped (not implemented yet)".
    strict=True treats those skips as "not done". Returns True when done.
    """
    tests_dir = config.PROJECT_ROOT / "tests"
    paths = [str(tests_dir / t) for t in targets] or [str(tests_dir)]
    select = ["-k", k] if k else []
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-header", *select, *paths],
        cwd=config.PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    output = (result.stdout + result.stderr).strip()
    print(output[-6000:])
    summary = output.splitlines()[-1] if output else ""
    ok = result.returncode == 0
    if strict:
        ok = ok and "passed" in summary and "skipped" not in summary
    print("\n✓ tests passed" if ok else "\n✗ not done yet: read the output above")
    return ok


def log_result(name: str, group: str, metrics: dict) -> pd.DataFrame:
    """Save one row of headline numbers to reports/results.csv and return the whole table.

    group is a label like "battery 2025" or "forecast val". Logging the same name + group
    again replaces the old row. The README results come from this file.
    """
    row = {"name": name, "group": group, "date": pd.Timestamp.now().strftime("%Y-%m-%d")}
    row.update({k: round(float(v), 5) for k, v in metrics.items()})
    if config.RESULTS_FILE.exists():
        table = pd.read_csv(config.RESULTS_FILE)
        table = table[~((table["name"] == name) & (table["group"] == group))]
    else:
        table = pd.DataFrame()
    table = pd.concat([table, pd.DataFrame([row])], ignore_index=True)
    config.RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(config.RESULTS_FILE, index=False)
    return table


def save_fig(name: str, fig=None) -> Path:
    """Save a matplotlib figure to reports/figures/<name>.png (for the README).

    Call it in the SAME cell that draws the plot: once a cell finishes,
    Jupyter closes the figure and plt.gcf() is a new blank one.
    """
    fig = fig or plt.gcf()
    path = config.FIGURES_DIR / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"saved {path.relative_to(config.PROJECT_ROOT)}")
    return path
