# ercot-power-desk

- Portfolio project: ERCOT day-ahead prices. V1 history explorer → V2 battery LP + backtest → V3 quantile forecast → V4 live updates (GitHub Actions). Plan, checklist and "Next step" live in ROADMAP.md: read it first and update it when a phase ends.
- Mode: **Pair**. The user writes every ✏️ notebook cell (notebooks/) and every `NotImplementedError` body in src/ercot_desk/. Explain the idea and the goal, give hints that name the first problem, review pasted code. Don't hand over full command-by-command solutions unless the user explicitly asks for that one piece.
- The user is a pandas/terminal beginner: be concrete about () vs [], paths, chaining.
- Provided infrastructure: ✅ check cells, tests/, utils.py, config.py values, battery.BatterySpec/assert_feasible, the app layout and its Daily shape tab, the workflows. Fix it if it's wrong; never weaken a check or test to make the user's code pass.
- The root notebooks (01_data_cleaning_recovered, 02_hourly_prices, 03_hub_spreads) are the user's early exploration: never edit or delete them.
- Run tests: `.venv/bin/python -m pytest` (unimplemented functions show as SKIPPED). Lint: `.venv/bin/ruff check src tests app`.
- Never invent results. README and resume numbers come only from reports/results.csv or notebook outputs.
- Keep backtests honest: perfect foresight is the ceiling, decisions use only earlier days, energy-only DAM arbitrage (no ancillary services, real-time prices or degradation). Flag DST days, Winter Storm Uri (Feb 2021) and RTC+B (Dec 5, 2025).
- The V3 test period (from RTC+B on) is scored once, in v3_2. Flag any tuning on it.
- config.DAM_CSV_COLUMNS (V4 daily CSV column names) is unverified until the user's first real download in v4_1 step 2.
- data/raw stays out of git; data/clean/dam_prices.parquet and forecasts.parquet are committed (the app needs them).
