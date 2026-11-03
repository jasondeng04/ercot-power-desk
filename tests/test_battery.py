"""V2 tests: src/ercot_desk/battery.py"""

import numpy as np
import pytest

from ercot_desk.battery import BatterySpec, assert_feasible, fixed_schedule, optimize_day

LOSSLESS = BatterySpec(power_mw=1, energy_mwh=1, rte=1.0, max_cycles=None, soc_start=0.0)


def random_prices(n=24, seed=0):
    rng = np.random.default_rng(seed)
    return 30 + 20 * np.sin(np.arange(n) / 24 * 2 * np.pi) + rng.normal(0, 8, n)


def test_toy_day():
    sched = optimize_day([20, 10, 60, 30], LOSSLESS)
    assert sched["revenue"].sum() == pytest.approx(50.0, abs=1e-4), "charge at 10, discharge at 60"
    assert_feasible(sched, LOSSLESS)


def test_columns_and_rows():
    sched = optimize_day(random_prices(), BatterySpec())
    assert list(sched.columns) == ["price", "charge", "discharge", "soc", "net", "revenue"]
    assert len(sched) == 24


def test_feasible_default_spec():
    for seed in range(3):
        assert_feasible(optimize_day(random_prices(seed=seed), BatterySpec()), BatterySpec())


def test_flat_prices_earn_nothing():
    sched = optimize_day(np.full(24, 40.0), BatterySpec())
    assert abs(sched["revenue"].sum()) < 1e-4


def test_losses_cost_money():
    p = random_prices(seed=1)
    lossless = optimize_day(p, BatterySpec(rte=1.0))["revenue"].sum()
    lossy = optimize_day(p, BatterySpec(rte=0.8))["revenue"].sum()
    assert lossy < lossless


def test_cycle_limit():
    spec = BatterySpec(max_cycles=0.5)
    sched = optimize_day(random_prices(seed=2), spec)
    assert_feasible(sched, spec)
    assert (sched["discharge"] / spec.eta).sum() <= 0.5 * spec.energy_mwh + 1e-4


@pytest.mark.parametrize("n", [23, 25])
def test_dst_day_lengths(n):
    sched = optimize_day(random_prices(n), BatterySpec())
    assert len(sched) == n
    assert_feasible(sched, BatterySpec())


def test_fixed_schedule_lossless():
    spec = BatterySpec(power_mw=1, energy_mwh=2, rte=1.0, max_cycles=1.0, soc_start=0.0)
    sched = fixed_schedule(24, [1, 2, 3], [18, 19, 20], spec)
    assert sched["charge"].tolist()[1:4] == pytest.approx([1, 1, 0])
    assert sched["discharge"].tolist()[18:21] == pytest.approx([1, 1, 0])
    assert_feasible(sched, spec)


def test_fixed_schedule_with_losses():
    spec = BatterySpec(power_mw=1, energy_mwh=2, rte=0.81, max_cycles=1.0, soc_start=0.0)
    sched = fixed_schedule(24, [1, 2, 3], [18, 19, 20], spec)
    assert_feasible(sched, spec)
    assert sched.loc[3, "soc"] == pytest.approx(2.0), "fills to capacity"
    assert sched["discharge"].sum() == pytest.approx(1.8), "2 MWh stored x 0.9 = 1.8 MWh delivered"
    others = [h for h in range(24) if h not in (1, 2, 3, 18, 19, 20)]
    assert (sched.loc[others, ["charge", "discharge"]] == 0).all().all(), "only act in the windows"
