"""V2 · Phase 4: battery dispatch as a linear program, plus a fixed-hours rule.

Workflow: notebooks/v2_1_battery_lp.ipynb, then run run_tests("test_battery.py").
A schedule is a DataFrame with one row per hour and columns
charge (MW from the grid), discharge (MW to the grid), soc (MWh at the END of the hour), net (= discharge - charge).
Prices are $/MWh for 1-hour periods, so revenue = sum(price * net).
"""

from dataclasses import dataclass

import cvxpy as cp
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BatterySpec:
    """Provided. Defaults: a 1 MW / 2 MWh battery (2-hour duration)."""

    power_mw: float = 1.0
    energy_mwh: float = 2.0
    rte: float = 0.85  # round-trip efficiency: energy out / energy in
    max_cycles: float | None = 1.0  # full discharges per day; None = no limit
    soc_start: float = 0.5  # share of energy_mwh at the start AND end of every day

    @property
    def eta(self) -> float:
        """One-way efficiency, split evenly between charging and discharging."""
        return self.rte**0.5

    @property
    def soc0(self) -> float:
        return self.soc_start * self.energy_mwh


DEFAULT_SPEC = BatterySpec()


def optimize_day(prices, spec: BatterySpec = DEFAULT_SPEC) -> pd.DataFrame:
    """Best possible schedule for one day if you knew `prices` in advance (a linear program).

    With T = len(prices), variables charge c_t >= 0, discharge d_t >= 0, soc s_t:
        maximize   sum_t price_t * (d_t - c_t)
        subject to s_t = s_{t-1} + eta * c_t - d_t / eta     (s_0 = spec.soc0, before hour 1)
                   0 <= s_t <= energy_mwh,  c_t <= power_mw,  d_t <= power_mw
                   s_T = spec.soc0                         (end the day where it started)
                   sum_t d_t / eta <= max_cycles * energy_mwh   (only if max_cycles is not None)
    Solve with cvxpy, solver=cp.HIGHS.
    Return a DataFrame with columns price, charge, discharge, soc, net, revenue (= price * net),
    one row per hour in the same order as `prices`. Works for any T (23, 24 or 25).
    """
    prices = np.asarray(prices)
    T = len(prices)
    c = cp.Variable(T, nonneg=True)  # charge
    d = cp.Variable(T, nonneg=True)  # discharge
    s = cp.Variable(T + 1, nonneg=True)  # state of charge
    balance = s[1:] == s[:-1] + spec.eta * c - d / spec.eta
    soc_bounds = [s[1:] <= spec.energy_mwh]
    power_bounds = [c <= spec.power_mw, d <= spec.power_mw]
    start = [s[0] == spec.soc0]
    end = [s[-1] == spec.soc0]
    constraints = [balance] + soc_bounds + power_bounds + start + end
    if spec.max_cycles is not None:
        cycle_limit = [cp.sum(d) / spec.eta <= spec.max_cycles * spec.energy_mwh]
        constraints += cycle_limit
    objective = cp.Maximize(prices @ (d - c))
    problem = cp.Problem(objective, constraints)
    problem.solve(solver=cp.HIGHS)
    schedule = pd.DataFrame(
        {
            "price": prices,
            "charge": c.value,
            "discharge": d.value,
            "soc": s.value[1:],
            "net": d.value - c.value,
            "revenue": prices * (d.value - c.value),
        }
    )
    return schedule


def fixed_schedule(n_hours: int, charge_hours, discharge_hours, spec: BatterySpec = DEFAULT_SPEC) -> pd.DataFrame:
    """A price-blind rule: the same schedule every day.

    Walk through hours 0..n_hours-1 keeping track of soc (start at spec.soc0):
      - in a charge hour: charge as much as fits: min(power_mw, (energy_mwh - soc) / eta)
      - in a discharge hour: discharge as much as is stored, within the daily cycle limit:
        min(power_mw, soc * eta, remaining cycle allowance * eta)
      - otherwise: do nothing
    The rule doesn't force soc back to soc0 at the end of the day; in practice choose
    windows that charge and discharge the same amount.
    Return columns charge, discharge, soc, net.
    """
    raise NotImplementedError("V2 Phase 5: notebook v2_2 step 3")


def assert_feasible(
    schedule: pd.DataFrame, spec: BatterySpec = DEFAULT_SPEC, tol: float = 1e-5, end_at_start: bool = True
) -> None:
    """Provided: raise AssertionError if a schedule breaks a physical limit."""
    c = schedule["charge"].to_numpy()
    d = schedule["discharge"].to_numpy()
    s = schedule["soc"].to_numpy()
    assert (c >= -tol).all() and (c <= spec.power_mw + tol).all(), "charge outside [0, power_mw]"
    assert (d >= -tol).all() and (d <= spec.power_mw + tol).all(), "discharge outside [0, power_mw]"
    assert (s >= -tol).all() and (s <= spec.energy_mwh + tol).all(), "soc outside [0, energy_mwh]"
    expected = spec.soc0 + np.cumsum(spec.eta * c - d / spec.eta)
    assert np.allclose(s, expected, atol=1e-4), "soc doesn't follow s_t = s_(t-1) + eta*c_t - d_t/eta"
    assert np.allclose(schedule["net"], d - c, atol=1e-6), "net should be discharge - charge"
    if end_at_start:
        assert abs(s[-1] - spec.soc0) < 1e-4, "the day should end at soc0"
    if spec.max_cycles is not None:
        assert (d / spec.eta).sum() <= spec.max_cycles * spec.energy_mwh + 1e-4, "daily cycle limit exceeded"
