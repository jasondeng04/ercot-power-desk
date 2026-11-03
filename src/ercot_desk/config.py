"""Project settings shared by notebooks, src modules, tests and the app.

Notebooks use it as:  from ercot_desk import config
"""

from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"  # one ERCOT xlsx per year: 2021.xlsx, 2022.xlsx, ...
CLEAN_DIR = DATA_DIR / "clean"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

STORE_FILE = CLEAN_DIR / "dam_prices.parquet"  # V1 output: every year, all 15 points, tidy
FEATURES_FILE = CLEAN_DIR / "forecast_features.parquet"  # V3 notebook 1 output
FORECASTS_FILE = CLEAN_DIR / "forecasts.parquet"  # V3 notebook 2 output (val + test quantiles)
RESULTS_FILE = REPORTS_DIR / "results.csv"  # headline numbers, via utils.log_result

# ── Raw data (ERCOT report 13060, "Historical DAM Load Zone and Hub Prices") ──
YEARS = [2021, 2022, 2023, 2024, 2025, 2026]  # load these if data/raw/<year>.xlsx exists
TIMEZONE = "America/Chicago"  # ERCOT delivery dates and hours are Central Prevailing Time

# Column names in the raw xlsx files
RAW_COLUMNS = ["Delivery Date", "Hour Ending", "Repeated Hour Flag", "Settlement Point", "Settlement Point Price"]

# Tidy store schema (V1 tidy()): every later module uses these names
STORE_COLUMNS = ["point", "date", "hour", "ts_local", "ts_utc", "price", "repeated"]

HUBS = ["HB_HOUSTON", "HB_NORTH", "HB_SOUTH", "HB_WEST", "HB_PAN"]
LOAD_ZONES = ["LZ_AEN", "LZ_CPS", "LZ_HOUSTON", "LZ_LCRA", "LZ_NORTH", "LZ_RAYBN", "LZ_SOUTH", "LZ_WEST"]
AVERAGES = ["HB_BUSAVG", "HB_HUBAVG"]
ALL_POINTS = HUBS + AVERAGES + LOAD_ZONES  # the 15 points in the files

MAIN_POINT = "HB_WEST"  # widest daily spreads in your 2025 notebook: the most interesting battery site

# ── Market events to flag in charts and results ──────────────────────────
URI_START, URI_END = "2021-02-13", "2021-02-20"  # Winter Storm Uri
RTC_B_DATE = "2025-12-05"  # first operating day of Real-Time Co-optimization plus Batteries

# ── V2 battery backtest ───────────────────────────────────────────────────
BACKTEST_START = "2025-01-01"  # backtest from here to the last date in the store (crosses RTC+B)
# The fixed-hours rule picks its hours from the days BEFORE this date, so it never sees the future.

# ── V3 forecast ───────────────────────────────────────────────────────────
QUANTILES = [0.1, 0.5, 0.9]
TRAIN_END = "2024-12-31"  # train: through 2024
VAL_END = "2025-12-04"  # validation: 2025 up to the day before RTC+B
# test: RTC_B_DATE onward (a market-design change: the hardest, most honest test)

# ── V4 live data (ERCOT public document list, no login) ──────────────────
DAILY_REPORT_ID = 12331  # "DAM Settlement Point Prices" (NP4-190-CD), one CSV zip per DAM run
HISTORICAL_REPORT_ID = 13060  # the yearly files you downloaded by hand
DOC_LIST_URL = "https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={report_id}"
DOWNLOAD_URL = "https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={doc_id}"
# Daily CSV column -> raw xlsx column. VERIFY against your first real download (V4 notebook step 2).
DAM_CSV_COLUMNS = {
    "DeliveryDate": "Delivery Date",
    "HourEnding": "Hour Ending",
    "DSTFlag": "Repeated Hour Flag",
    "SettlementPoint": "Settlement Point",
    "SettlementPointPrice": "Settlement Point Price",
}

RANDOM_STATE = 42
