import numpy as np
import pandas as pd
import pytest
from cabin import cars


def fake(path, stopped_watts, moving_watts=9000):
    """Two 20 s stops with driving between them, 10 Hz, phase 5, plus a phase 4 that must be ignored."""
    rows = []
    for phase, watts in ((4, 99999), (5, stopped_watts)):
        for i in range(600):
            stop = i < 200 or i >= 400
            settling = stop and (i % 400) < 30  # first 3 s of each stop
            p = (50000 if settling else watts) if stop else moving_watts
            rows.append((i / 10, 0 if stop else 20, -8, 30, phase, 400, p / 400))
    pd.DataFrame(rows, columns=["Time[sec]", "Dyno_Speed[mph]", "Test_Cell_Temp[C]", "Test_Cell_RH[%]", "Phase_#",
                                "HV_Battery_Voltage[V]", "HV_Battery_Current[A]"]).to_csv(path, sep="\t", index=False)


def test_climate_power_is_stopped_power_minus_climate_off(tmp_path, monkeypatch):
    (tmp_path / "x").mkdir()
    fake(tmp_path / "x" / "1 Test Data.txt", 300)
    fake(tmp_path / "x" / "2 Test Data.txt", 2300)
    monkeypatch.setattr(cars, "ROOT", tmp_path)
    monkeypatch.setitem(cars.CARS, "X", ("x", "electric heater", {"off": [("1", 5)], "cold": [("2", 5)]}))
    r = cars.climate("X", "cold")
    assert r["power"] == pytest.approx(2000) and r["base"] == pytest.approx(300)
    assert r["temp"] == -8 and r["n"] == 2
    assert cars.climate("X", "hot") is None


def test_every_car_has_a_heater_type_and_a_climate_off_test():
    for folder, heater, tests in cars.CARS.values():
        assert heater in ("heat pump", "electric heater") and {"off", "cold", "hot"} <= set(tests)
