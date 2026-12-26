import numpy as np
import pytest
from cabin.recirculation import Cabin, dew_point, drive, fresh_for_co2, glass_temperature, settled


def test_settled_power_is_loss_times_temperature_gap():
    c = Cabin(total_loss=75, wall_loss=36)
    s = settled(c, outside=0, recirculated=0.0)
    assert s["heat"] == pytest.approx(75 * 22)


def test_full_loss_split_adds_up():
    c = Cabin(total_loss=75, wall_loss=36)
    assert c.wall_loss + c.fresh_max * 1.2 * 1.006 == pytest.approx(75, rel=1e-6)


def test_co2_by_hand():
    # One person, 18.75 L/h, needs 8.98 L/s of fresh air for 1000 ppm with 420 ppm outside.
    assert fresh_for_co2(1, 1000) == pytest.approx(18.75 / 3600 / 580e-6)


def test_drive_settles_to_the_steady_answer():
    c = Cabin()
    s = settled(c, 0, 0.5, people=2)
    d = drive(c, 0, 0.5, people=2, minutes=300)
    assert d["heat"][-1] == pytest.approx(s["heat"], rel=0.01)
    assert d["co2"][-1] == pytest.approx(s["co2"], rel=0.01)
    assert d["water"][-1] == pytest.approx(s["water"], rel=0.01)


def test_energy_balance_over_a_drive():
    c = Cabin()
    d = drive(c, 0, 0.0, minutes=30)
    stored = c.air_c * (d["air"][-1] - d["air"][0]) + c.interior_c * (d["interior"][-1] - d["interior"][0])
    lost = 75 * np.sum(d["air"][1:] - 0) * d["dt"]
    assert d["energy"] == pytest.approx(stored + lost, rel=2e-3)


def test_recirculation_uses_less_heat_and_raises_co2():
    a, b = drive(Cabin(), 0, 0.0), drive(Cabin(), 0, 0.7)
    assert b["energy"] < a["energy"] and b["co2"][-1] > a["co2"][-1]


def test_dew_point_and_glass():
    assert dew_point(7.6) == pytest.approx(10.0, abs=0.3)  # 7.6 g/kg at 1 atm
    assert glass_temperature(0, 22) == pytest.approx(4.4)
