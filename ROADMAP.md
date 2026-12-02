# Roadmap: ERCOT Power Desk

> **▶ Next step:** Phase 5: work through `notebooks/v2_2_backtest.ipynb` (`backtest.py`, `battery.fixed_schedule`).
> *(Update this line at the end of every session.)*

---

## 1. What you're building

A desk-style tool for ERCOT's day-ahead power market, in four versions that each work on their own:

| version | what it does | what it shows an employer |
|---|---|---|
| **V1 · Explorer** | 2021→today hourly prices at 5 hubs + 8 load zones: profiles, heat maps, hub spreads, yearly stats, in a live Streamlit app | clean data engineering (DST, validation), market intuition (duck curve, congestion, negative prices) |
| **V2 · Battery** | a linear program that schedules a 1 MW / 2 MWh battery; a backtest of realistic strategies against perfect foresight | optimization, honest backtesting, $/kW-yr and capture rates: the language of storage developers and consultants |
| **V3 · Forecast** | q10 / q50 / q90 forecasts of tomorrow's 24 prices, tested after the Dec 2025 market redesign; a battery driven by the forecast | time-series ML without look-ahead, probabilistic forecasting, tying a model to money |
| **V4 · Live** | ERCOT's public feed → validated, idempotent append → GitHub Actions every day → app always current | production habits: automation, idempotency, data contracts |

Brattle interviews start in November 2026, so **V1 comes first and goes live**. V2 adds the quant value.

**Mode: Pair.** You write the code. The setup, notebook structure, notes, checks, tests, app layout and workflows are provided. Claude explains, hints and reviews, and doesn't fill in your cells.

**Your early notebooks stay where they are, untouched.** New work lives in `notebooks/` and `src/ercot_desk/`, and builds on them:

| your notebook | what's in it | where it goes now |
|---|---|---|
| `01_data_cleaning_recovered.ipynb` | your Oct 22 cleaning (recovered from VS Code's history): sheets, `Hour = HE − 1`, DST via the repeated-hour flag, UTC, parquet | **Phase 1** starts from it: v1_1 steps 1–3 reuse this code, then it moves into `load_data.py` |
| `01_data_cleaning.ipynb` | empty since Oct 27 | nothing; delete it once you've checked the recovered copy |
| `02_hourly_prices.ipynb` | hourly mean vs median, top spikes, duckdb SQL, 5-hub chart, West − Houston spread | **Phase 2**: v1_2 steps 1 and 3 turn these into `hourly_profile` and `spread_by_hour`, shown in the app's Daily shape and Hub spreads tabs |
| `03_hub_spreads.ipynb` | one empty cell | covered by v1_2 step 3; nothing to move |

`02` reads your old `data/clean/dam_2025.parquet` with the original column names, so it keeps working on this machine. That file isn't in git, so it won't exist in a fresh clone. New work uses the tidy store's short names.

---

## 2. How every session works

1. `code ~/Coding/Projects/ercot-power-desk`, then read **Next step** above.
2. Open the phase's notebook and pick the kernel **Python (ercot-power-desk)**. Run the 📦 SETUP cell.
3. For each step: read **Why → Do → Python notes**, write the ✏️ cell, then run the ✅ check right after it.
4. When a step says *write it in `src/ercot_desk/...`*, the docstring is the spec and the check runs its tests.
5. Fill **📝 My notes** as you go.
6. End of session: commit, update **Next step**, tick the checklist, add a line to the progress log.

```bash
git add -A && git commit -m "Phase N: <what you did>"
```

**Honesty rules:** perfect foresight is a ceiling, not a strategy. Every other decision may use only earlier days. Numbers in the README or on your resume come from `reports/results.csv` or notebook output. The V3 test period is scored once.

---

## 3. Timeline (about 4–5 hrs/week on ERCOT, starting week of Nov 2, 2026)

| Phase | Work | Hours | Target (week of) | Done |
|---|---|---|---|---|
| 0 | First commit; check the recovered notebook | 0.5 | Nov 2 | [x] |
| 1 | `v1_1_load_all_years` → `load_data.py` (download 2021–2024) | 3 | Nov 2 | [x] |
| 2 | `v1_2_price_patterns` → `analysis.py` | 3 | Nov 9 | [x] |
| 3 | App: Heat map / Hub spreads / Yearly stats tabs; deploy | 3 | Nov 16 | [x] |
| ⭐ | **V1 live**: link in README and on your resume | | **~Nov 20** | [ ] |
| — | *Akuna OA due Nov 28: skip or go light* | | Nov 23 | |
| 4 | `v2_1_battery_lp` → `battery.optimize_day` | 4 | Nov 30 | [x] |
| 5 | `v2_2_backtest` → `backtest.py`, `fixed_schedule`; app Battery tab | 4 | Dec 7 | [ ] |
| ⭐ | **V2 done**: battery result in README | | **~Dec 14** | [ ] |
| 6 | `v3_1_forecast_setup` → `forecast.py` (features, pinball, baselines) | 3.5 | Dec 14 – Dec 21 | [ ] |
| 7 | `v3_2_quantile_model` → `forecast.py` (models) | 3.5 | Dec 28 – Jan 4 | [ ] |
| 8 | `v3_3_forecast_driven_battery`; app Forecast tab | 3 | Jan 11 | [ ] |
| ⭐ | **V3 done**: headline result | | **~Jan 15, 2027** | [ ] |
| 9 | `v4_1_live_updates` → `update.py` | 4 | Jan 18 – Jan 25 | [ ] |
| — | *CFA Level I window Feb 22–28: pause Feb 1 – Feb 28* | | Feb | |
| 10 | GitHub Actions daily job, app Latest tab, final polish | 3 | Mar 1 | [ ] |

**Total ≈ 38 hours.** The credit-default project runs alongside it at 2–3 hrs/week. Until V1 is live here, keep that one at Phase 0–1 pace. If a week is short, V1 wins.

---

## 4. File map

`you` = you write it. `provided` = done, just use it. `spec` = the docstring and tests define what you write.

```
ercot-power-desk/
├── ROADMAP.md                    provided  this plan
├── README.md                     you       public face; fill at each ⭐
├── AGENTS.md / CLAUDE.md         provided  project rules for Claude/Codex (Pair mode)
├── pyproject.toml                provided  makes src/ an installable package; pytest + ruff config
├── requirements.txt              provided  exact versions (Streamlit Cloud installs this)
├── .gitignore                    provided  raw data out; the tidy store and forecasts in (the app needs them)
├── .github/workflows/tests.yml          provided  lint + tests on every push
├── .github/workflows/update_prices.yml  provided  daily data update (Phase 10 switches the schedule on)
│
├── 01_data_cleaning_recovered.ipynb, 02_hourly_prices.ipynb, 03_hub_spreads.ipynb   yours, untouched
├── data/raw/<year>.xlsx          you       ERCOT yearly files (Phase 1 step 0); not in git
├── data/clean/dam_prices.parquet output    THE table: every year, 15 points, tidy (Phase 1, updated in V4)
├── data/clean/forecast_features.parquet, forecasts.parquet   output (V3)
├── reports/results.csv           output    headline numbers via log_result()
├── reports/figures/              output    PNGs for the README via save_fig()
│
├── notebooks/
│   ├── v1_1_load_all_years.ipynb          ✏️6  recovered code → functions, DST, validation, all years
│   ├── v1_2_price_patterns.ipynb          ✏️7  profiles, heat map, spreads, yearly stats, daily matrix, events
│   ├── v2_1_battery_lp.ipynb              ✏️7  LP on paper → cvxpy → a day → a year → sensitivity
│   ├── v2_2_backtest.ipynb                ✏️5  persistence, fixed hours, capture rates, RTC+B, hubs
│   ├── v3_1_forecast_setup.ipynb          ✏️4  timeline, pinball loss, leak-free features, splits, baselines
│   ├── v3_2_quantile_model.ipynb          ✏️6  LightGBM quantiles, crossing, calibration, test once
│   ├── v3_3_forecast_driven_battery.ipynb ✏️4  forecast → battery → capture rate (headline)
│   └── v4_1_live_updates.ipynb            ✏️4  ERCOT feed → parse → idempotent append → one command
│
├── src/ercot_desk/
│   ├── config.py     provided  paths, points, dates (Uri, RTC+B), splits, ERCOT URLs
│   ├── utils.py      provided  run_tests(), log_result(), save_fig()
│   ├── load_data.py  spec  P1  read_year, add_timestamps, tidy, validate, build_store (+ provided load_store)
│   ├── analysis.py   spec  P2  hourly_profile, month_hour_table, spread_by_hour, yearly_stats, daily_matrix, daily_spread
│   ├── battery.py    spec  P4–5 optimize_day, fixed_schedule (+ provided BatterySpec, assert_feasible)
│   ├── backtest.py   spec  P5  schedule_revenue, persistence, run_backtest, capture_rate (+ provided perfect_foresight)
│   ├── forecast.py   spec  P6–7 pinball_loss, coverage, make_features, empirical_quantile_baseline, split_by_date,
│   │                            fit_quantile_models, predict_quantiles
│   └── update.py     spec  P9  parse_doc_list, list_documents, download_csv, parse_dam_csv, update_store, main
│
├── tests/            provided  50 tests on tiny hand-made tables (DST days, empty sheets, LP toys, leakage)
└── app/streamlit_app.py   spec  layout + Daily shape tab done; you fill 6 tabs across phases 3, 5, 8, 10
```

**Run the tests any time:** `.venv/bin/python -m pytest`. Right now it shows 1 passed and 49 skipped. After Phase 9, all 50 pass.

---

## 5. Phases

Phases with a notebook are summarized here. The notebook walks each step. Phases 0, 3 and 10 are written out in full.

### Phase 0 · Setup and first commit (30 min)
Already done: Python packages added to your `.venv` (cvxpy, lightgbm, scikit-learn, plotly, holidays, pytest, …), the package installed in editable mode, and the kernel **Python (ercot-power-desk)** registered. `brew install libomp` was done for the credit project, and LightGBM needs it here too.

1. Open `01_data_cleaning_recovered.ipynb` and check it's your code from Oct 22.
2. ✓ First commit: done 2026-11-03 (the scaffold and your four early notebooks). Before this, the project had never been committed, which is how the cleaning notebook got lost. From now on, commit at the end of every session (§2).

### Phase 1 · All years, one tested table (3 h) · `v1_1_load_all_years.ipynb` → `load_data.py`
**Get the data (step 0):** the first cell lists ERCOT's yearly files and prints a download link per year. You need 2021–2024, and re-download 2026 because it updates weekly. Unzip each one, and save the `.xlsx` inside as `data/raw/<year>.xlsx`. Manual route if the link list fails: ERCOT → *Market Information* → *Data Product Details* `NP4-180-ER` (Historical DAM Load Zone and Hub Prices): https://www.ercot.com/mp/data-products/data-product-details?id=NP4-180-ER.

Then: fix the empty-sheet trap → timestamps with both DST days checked → tidy schema → `validate` → promote → `build_store` → `dam_prices.parquet` → a first look across years.
**Pitfalls:** empty sheets turning prices into text; `ambiguous=` must be a numpy bool array; using notebook variables inside `src/`.

### Phase 2 · Patterns as functions (3 h) · `v1_2_price_patterns.ipynb` → `analysis.py`
Hourly profile → month × hour heat map → West–Houston spread by year → yearly stats (negative hours, top-5% share) → `daily_matrix` (24 columns every day) → daily 2-hour spread → Uri and RTC+B before/after.

### Phase 3 · The app goes live (3 h) · `app/streamlit_app.py`
The layout, sidebar and the **Daily shape** tab are done. Run it:
```bash
.venv/bin/streamlit run app/streamlit_app.py
```
1. Fill `tab_heat_map`, `tab_spreads` and `tab_yearly` (each docstring names the functions). Copy the pattern from `tab_daily_shape`.
2. **Deploy** (Streamlit Community Cloud, free):
   - Create a GitHub repo and push: `gh repo create ercot-power-desk --public --source . --push`. Check `data/clean/dam_prices.parquet` is in it (`git ls-files data/clean`). It should be a few MB.
   - At share.streamlit.io: *Create app* → your repo → branch `main` (or `master`) → main file `app/streamlit_app.py`. In *Advanced settings* pick Python 3.13. Deploy.
   - Streamlit's deploy screens change; if a step looks different, follow their current docs.
3. Put the app link at the top of the README.

**Done when:** the public link loads, the 4 V1 tabs work, and the link is in the README. ⭐ **V1 live.**

### Phase 4 · Battery LP (4 h) · `v2_1_battery_lp.ipynb` → `battery.optimize_day`
LP on paper → toy by hand (50) → toy in cvxpy → `optimize_day` → one real day plotted → a year of perfect foresight ($/kW-yr) → spread proxy vs LP → sensitivity (duration, efficiency, cycles) → the simultaneous charge/discharge quirk.

### Phase 5 · Backtest (4 h) · `v2_2_backtest.ipynb` → `backtest.py`, `battery.fixed_schedule`
Persistence and perfect foresight through `run_backtest` → fixed hours chosen from earlier days only, starting each day empty → capture rates → before/after RTC+B → all five hubs.
**Then the app:** fill `tab_battery`. ⭐ **V2 done:** add the backtest table to the README.

### Phase 6 · Forecast setup (3.5 h) · `v3_1_forecast_setup.ipynb` → `forecast.py`
The DAM timeline (what's known when) → pinball loss by hand → `make_features` with no look-ahead → time splits (test starts at RTC+B) → baselines: persistence, seasonal naive, 28-day empirical quantiles.

### Phase 7 · Quantile model (3.5 h) · `v3_2_quantile_model.ipynb` → `forecast.py`
One LightGBM per quantile → crossing fix → scores vs baselines (pinball, coverage, width) → calibration and the hardest hours → refit on train + val, score the test once → save `forecasts.parquet`.

### Phase 8 · Forecast-driven battery (3 h) · `v3_3_forecast_driven_battery.ipynb`
Forecast table → model vs persistence vs perfect foresight on the same days → accuracy vs money → (optional) cautious battery.
**Then the app:** fill `tab_forecast`. ⭐ **V3 done:** headline result in the README.

### Phase 9 · Live updates (4 h) · `v4_1_live_updates.ipynb` → `update.py`
Document list → download one day → **check the CSV's column names against `config.DAM_CSV_COLUMNS`** (they're not verified yet) → parse with your V1 functions → idempotent `update_store` → `python -m ercot_desk.update`.

### Phase 10 · Automation and polish (3 h)
1. Push. On GitHub: *Actions* → **update prices** → *Run workflow*. Check that it finishes green and that a commit "Update DAM prices" appears (or nothing, if there was no new day).
   If the push step fails with a 403: *Settings* → *Actions* → *General* → *Workflow permissions* → *Read and write permissions*.
2. When a manual run works, uncomment the `schedule:` lines in `.github/workflows/update_prices.yml`, then commit and push. It now runs daily at 20:30 UTC.
3. Fill `tab_latest` in the app. Streamlit Cloud redeploys on every push, so the app shows each new day.
4. README: final results, 4–6 figures, limitations. Resume bullets (§7). Pitch (§8). Mock interview (§9).
5. Stretch: also run the V3 model in the daily job, and show tomorrow's forecast next to tomorrow's actual DAM prices.

---

## 6. Concept cheat sheet

| concept | one-line meaning |
|---|---|
| Day-ahead market (DAM) | auction on day D−1 that sets hourly prices for day D; bids close 10 a.m., results early afternoon |
| Settlement point, hub, load zone | priced locations; hubs are averages of many nodes, load zones are where load is charged |
| Hour ending vs hour beginning | ERCOT's "HE 01:00" covers 00:00–01:00, which this project calls hour 0 |
| DST days | 23 hours in March (HE 03:00 skipped), 25 in November (HE 02:00 twice, flagged `Y`) |
| Duck curve | midday prices sink under solar, then jump at sunset |
| Hub spread / congestion | transmission limits separate prices; West (wind, solar) vs Houston (load) |
| Negative prices | generators paid to keep running (tax credits, inflexible units) when supply swamps demand |
| Battery LP | $\max \sum_t p_t(d_t-c_t)$ s.t. $s_t = s_{t-1} + \eta c_t - d_t/\eta$, $0\le s_t\le E$, $c_t,d_t\le P$ |
| RTE, $\eta$ | round-trip efficiency; one-way $\eta = \sqrt{\text{RTE}}$ |
| Duration | energy ÷ power (2 MWh / 1 MW = 2 hours) |
| Perfect foresight | the LP on actual prices: a ceiling, not a strategy |
| Capture rate | strategy revenue ÷ perfect-foresight revenue |
| \$/kW-year | annual revenue per kW of power (÷ 1,000 for a 1 MW battery): how developers compare sites |
| Persistence | "tomorrow = today": the baseline every forecast must beat |
| Pinball loss | $L_q(y,f)=\max(q(y-f),(q-1)(y-f))$: the score for a q-quantile forecast |
| Coverage, width | share of actuals inside [q10, q90] (target 0.8) and its average width; judge both |
| Quantile crossing | separate models can give q10 > q50; fix by sorting each row |
| Look-ahead leakage | a feature that uses day D's prices to predict day D |
| Idempotent | running a job twice gives the same result as running it once |
| Winter Storm Uri | Feb 2021 grid emergency; extreme prices that dominate any 2021 average |
| RTC+B | Real-Time Co-optimization plus Batteries, live Dec 5, 2025: a market-design change your test period sits after |

---

## 7. Resume bullets (fill brackets only with your real numbers)

- Built a Streamlit dashboard of ERCOT day-ahead prices ([N] million hourly prices, 2021–[year]) with a validated, daylight-saving-safe pipeline that updates itself daily through GitHub Actions.
- Formulated battery arbitrage as a linear program (cvxpy) and backtested a 1 MW / 2 MWh battery at [hub]: perfect-foresight revenue of $[X]/kW-year, with simple strategies capturing [Y]% and a forecast-driven strategy [Z]%.
- Forecast next-day hourly prices with quantile gradient boosting (q10/q50/q90), beating persistence by [P]% on pinball loss and covering [C]% of prices with an 80% interval, tested after ERCOT's December 2025 market redesign.

---

## 8. Interview prep

**60-second pitch (fill in, then say it out loud):**
> I built a tool for the Texas day-ahead power market. First I cleaned five years of hourly prices, including the daylight-saving days, and put them in a dashboard that updates itself every day. Then I asked what a battery could earn: I wrote the dispatch as a linear program, and with perfect foresight a 2-hour battery at [hub] would have made $[X] per kW-year. A strategy that only uses yesterday's prices captured [Y]% of that. Finally I forecast tomorrow's prices with quantile models and tested them after ERCOT's December 2025 market redesign; planning the battery on that forecast captured [Z]%. I would point to [your most interesting finding] as the part I learned the most from.

**Question bank:**

| question | notebook |
|---|---|
| How did you handle daylight saving, and how do you know it's right? | v1_1 |
| What does your validation check, and when would it fire? | v1_1, v4_1 |
| Why are midday prices falling, and why do West and Houston differ? | v1_2 |
| Write the battery LP. Why is it linear? What does it leave out? | v2_1 |
| Why does doubling duration not double revenue? | v2_1 |
| What's a capture rate? Why does persistence do so well (or badly)? | v2_2 |
| What changed after RTC+B? What can't you conclude yet? | v1_2, v2_2, v3_2 |
| What do you know when you forecast tomorrow's DAM? Name a leaky feature. | v3_1 |
| Why quantiles? What's pinball loss? How do you judge an interval? | v3_1, v3_2 |
| Can a less accurate forecast earn more? | v3_3 |
| What happens if your daily job runs twice, or ERCOT corrects a price? | v4_1 |

---

## 9. Asking for help cheaply (copy-paste prompts)

Claude reads `AGENTS.md` in this folder, so it already knows the rules and the Pair mode.

- **Stuck on a check:** `ercot-power-desk, v1_1 step 2. My cell: <paste>. Error: <AssertionError line>. First problem only, no solution.`
- **Failing test:** `run_tests("test_battery.py") fails test_toy_day: <last 10 lines>. Hint only.`
- **Concept:** `Explain pinball loss with a 3-number example. I'm on ROADMAP Phase 6.`
- **Review a phase:** `Phase 5 done. Review backtest.py against its docstrings and the honesty rules; list problems only.`
- **Market question:** `Why did West hub prices go negative so often in 2025? Short answer, then what in my data would test it.`
- **Mock interview:** `Mock Brattle interview on ercot-power-desk: ask the §8 questions one at a time, then grade my answers.`
- **Resume:** `Resume ercot-power-desk from ROADMAP "Next step".`

---

## 10. Troubleshooting

| symptom | fix |
|---|---|
| Kernel not listed | *Select Kernel* → *Jupyter Kernel* → **Python (ercot-power-desk)**; re-register: `.venv/bin/python -m ipykernel install --user --name ercot-power-desk --display-name "Python (ercot-power-desk)"` |
| `ModuleNotFoundError: ercot_desk` | `.venv/bin/pip install -e .` from the project folder |
| Prices are `object` / averages fail | an empty sheet got concatenated: skip sheets with `len(s) == 0` |
| `AmbiguousTimeError` | pass `ambiguous=` a numpy bool array (`(flag == "N").to_numpy()`), not a Series |
| `NonExistentTimeError` | an hour that doesn't exist on the spring-forward day: check how you computed `Hour` from Hour Ending |
| cvxpy says `infeasible` | the spec can't be met (e.g. `soc_start` × energy above capacity, or the end-of-day rule): print the spec |
| cvxpy can't find HIGHS | `.venv/bin/python -c "import cvxpy; print(cvxpy.installed_solvers())"`; reinstall cvxpy if HIGHS is missing |
| `Library not loaded: libomp.dylib` (LightGBM) | `brew install libomp` |
| Backtest is slow | each day is an LP: test on one month first (`start=`, `end=`) |
| `update` finds a gap | the daily feed keeps about a month; re-download the current year's xlsx, rebuild the store, then update |
| Actions push fails (403) | repo *Settings* → *Actions* → *General* → *Workflow permissions* → read and write |
| Streamlit Cloud can't import `ercot_desk` | the app adds `src/` to the path itself; check the main file path is `app/streamlit_app.py` |
| You broke a notebook | `git checkout -- notebooks/<file>.ipynb` restores the last commit, so commit often |

---

## 11. Stretch ideas

- **Real-time prices:** add the RTM hub prices (report NP6-785-ER) and study the DA–RT spread; re-run the battery on RT.
- **Ancillary services:** co-optimize energy and reserves in the LP. This is where most ERCOT battery revenue comes from, and what RTC+B changed.
- **Degradation:** add a \$/MWh throughput cost and watch the optimal cycling fall.
- **Better features:** ERCOT load, wind and solar forecasts as inputs to V3.
- **Conformal intervals:** calibrate the q10–q90 band on recent errors so coverage holds after regime changes.
- **Texas map:** plotly choropleth of load-zone prices by hour.

---

## 12. Progress log

| date | phase | done this session | next |
|---|---|---|---|
| 2026-10-22 | V1 | (you) 2025 loaded and cleaned, DST handled, parquet saved | hourly charts |
| 2026-10-23 | V1 | (you) hourly profile, mean vs median, top spikes, 5-hub chart, West–Houston spread, duckdb | functions + pipeline |
| 2026-11-03 | setup | cleaning notebook recovered; scaffold: package, 8 notebooks, 50 tests, app, workflows; verified end to end on the real 2025–2026 files; first commit | Phase 0 check, Phase 1 |
| by 2026-11-10 | 1 | (you) `load_data.py` done, 12/12 tests; store 2021-01-01 to 2026-10-17, 761,745 rows, full hours every year | Phase 2: v1_2 |
| 2026-12-01 | 2–3 | (you) `analysis.py` done (6 functions), v1_2 figures + notes; Heat map, Hub spreads, Yearly stats tabs; pushed to GitHub, deployed at https://ercot-power-desk.streamlit.app/ | Phase 4: v2_1 |
| 2026-12-02 | 4 | (you) `optimize_day` done (8/8 battery tests); 2025 perfect foresight $37,137 per MW ($37.1/kW-yr), best month May, worst Sep; spread proxy corr 0.99; sensitivity 1h/2h/4h $19.9k/$37.1k/$60.5k, 2 cycles $44.1k; 0 simultaneous charge/discharge hours | Phase 5: v2_2 |
