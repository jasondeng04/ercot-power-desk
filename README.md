# ERCOT Power Desk

Texas (ERCOT) day-ahead electricity prices: how they behave, what a battery could earn from them, how well tomorrow's prices can be forecast, and a dashboard that updates itself every day.

**Live app:** https://ercot-power-desk.streamlit.app/

> **Status:** in progress. See [ROADMAP.md](ROADMAP.md). Numbers below are filled in only from `reports/results.csv`.

## What's inside

| part | question | method |
|---|---|---|
| **V1 · Price explorer** | When are prices high, low or negative, and how do hubs differ? | multi-year tidy dataset with DST-safe timestamps; hourly profiles, heat maps, hub spreads, yearly statistics |
| **V2 · Battery arbitrage** | What could a 1 MW / 2 MWh battery earn in the day-ahead market? | linear program (cvxpy) for daily dispatch; backtest of perfect foresight vs persistence vs fixed hours; capture rates; sensitivity; hubs; before/after RTC+B |
| **V3 · Price forecast** | Can tomorrow's hourly prices be forecast with honest uncertainty? | leak-free features, quantile gradient boosting (q10/q50/q90), pinball loss, coverage; tested after the Dec 2025 market redesign; forecast-driven battery |
| **V4 · Live updates** | Can it stay current with no manual work? | ERCOT public feed → validated, idempotent append → GitHub Actions daily job → Streamlit app |

## Data

ERCOT report NP4-180-ER, *Historical DAM Load Zone and Hub Prices* (yearly files, 2021 onward), and NP4-190-CD, *DAM Settlement Point Prices* (daily, for live updates). Hourly prices for 5 trading hubs, 2 hub averages and 8 load zones.

## Results

_To be filled from `reports/results.csv` as phases finish._

| | result |
|---|---|
| Perfect-foresight battery revenue, main hub | |
| Capture rate: persistence / fixed hours / forecast-driven | |
| Forecast: mean pinball loss vs best baseline; 80% interval coverage | |

## How to run

```bash
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e ".[dev]"
# put the yearly ERCOT files in data/raw/<year>.xlsx (see ROADMAP Phase 1)
.venv/bin/python -m pytest
.venv/bin/streamlit run app/streamlit_app.py
.venv/bin/python -m ercot_desk.update      # append the newest day-ahead prices
```

## Limitations

_To be filled: energy-only day-ahead arbitrage (no ancillary services, real-time prices or degradation), price-taker assumption, two DST hours a year approximated, one market (ERCOT)._
