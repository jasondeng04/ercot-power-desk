"""V4 · Phase 9: pull new day-ahead prices from ERCOT and append them to the store.

ERCOT posts a CSV zip of all settlement-point prices after each day-ahead market run
(report 12331), and keeps about a month of them in a public document list (no login).

    python -m ercot_desk.update            # fetch any missing recent days, update the store
    python -m ercot_desk.update --dry-run  # show what would be fetched

Workflow: notebooks/v4_1_live_updates.ipynb, then run run_tests("test_update.py").
"""

import argparse
import io  # noqa: F401  (you'll need it for the zip bytes)
import zipfile  # noqa: F401

import pandas as pd
import requests  # noqa: F401

from ercot_desk import config
from ercot_desk.load_data import add_timestamps, tidy, validate  # noqa: F401  (reuse V1)


def parse_doc_list(payload: dict) -> pd.DataFrame:
    """Turn ERCOT's document-list JSON into a DataFrame, newest first.

    payload["ListDocsByRptTypeRes"]["DocumentList"] is a list of {"Document": {...}}.
    Keep: doc_id (DocID, str), friendly_name (FriendlyName), publish_time (PublishDate as a
    tz-aware Timestamp), name (ConstructedName). Keep only CSV files (friendly_name ends with "_csv").
    """
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 1")


def list_documents(report_id: int = config.DAILY_REPORT_ID) -> pd.DataFrame:
    """GET config.DOC_LIST_URL (timeout=30), raise on HTTP errors, return parse_doc_list(...)."""
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 1")


def download_csv(doc_id: str) -> pd.DataFrame:
    """GET config.DOWNLOAD_URL for doc_id; the response body is a zip holding one CSV.
    Return that CSV as a DataFrame (zipfile.ZipFile(io.BytesIO(response.content)))."""
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 2")


def parse_dam_csv(raw: pd.DataFrame) -> pd.DataFrame:
    """One day's CSV -> rows in the store schema.

    Keep only the 15 points in config.ALL_POINTS, rename columns with config.DAM_CSV_COLUMNS
    (so they match the yearly xlsx), make the price float, then reuse add_timestamps and tidy.
    """
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 3")


def update_store(store: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """Append `new` to `store`. Where both have the same (point, ts_utc), keep the row from `new`
    (ERCOT sometimes re-posts corrected prices). Sort by point then ts_utc, fresh index,
    validate, and return. Running it twice with the same `new` must change nothing."""
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 4")


def main(argv: list[str] | None = None) -> None:
    """V4 Phase 9 step 5: list documents -> keep the CSVs published in the last --days days
    -> download_csv -> parse_dam_csv -> update_store (overlap is harmless) -> save config.STORE_FILE.
    Print one line per document and a final summary (rows before/after, last date).
    With --dry-run, only print what you'd fetch."""
    parser = argparse.ArgumentParser(description="Append new ERCOT day-ahead prices to the store.")
    parser.add_argument("--days", type=int, default=7, help="look back this many days of postings")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)  # noqa: F841
    raise NotImplementedError("V4 Phase 9: notebook v4_1 step 5")


if __name__ == "__main__":
    main()
