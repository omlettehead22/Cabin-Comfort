import numpy as np
import pandas as pd
import pytest
from cabin import instrumented
from cabin.instrumented import simulate
from cabin.recirculation import Cabin
from cabin.warmup import LOSS, cabin_air, fit, typical_error

t = np.arange(0, 20000, 5.0)


def test_warm_up_settles_where_heat_equals_loss():
    air = cabin_air((150, 60, 20, 150), np.arange(0, 400000, 20.0), np.full(20000, -7.0), np.full(20000, LOSS * 29), -7)
    assert air[-1] == pytest.approx(22, abs=.05)


def test_bigger_interior_warms_more_slowly():
    out, q = np.full(len(t), 0.0), np.full(len(t), 2000.0)
    assert cabin_air((300, 60, 20, 150), t, out, q, 0)[200] < cabin_air((50, 60, 20, 150), t, out, q, 0)[200]


def test_fit_recovers_a_cabin_it_made():
    s = np.arange(0, 4000, 10.0)
    out, q = np.full(len(s), -7.0), np.where(s < 1500, 5000.0, 2500.0)
    true = cabin_air((170, 80, 15, 200), s, out, q, -7)
    assert typical_error(fit(s, out, q, true), s, out, q, true) < .1


def test_old_model_matches_hand_balance():
    d = pd.DataFrame(dict(t=np.arange(0, 60000, 5.0)))
    d["cell"], d["cabin"] = 0.0, 0.0
    assert simulate(Cabin(), d, np.full(len(d), 1500.0))[-1] == pytest.approx(20, abs=.1)


def test_bolt_heater_uses_current_and_voltage_and_drops_bad_rows(tmp_path, monkeypatch):
    (tmp_path / "bolt").mkdir()
    cols = {"Time[s]_RawFacilities": [0, .5, 1], "Exhaust_Bag": 5, "Dyno_Spd[mph]": 0, "Cell_Temp[C]": -7, "Cell_RH[%]": 10,
            "Cabin_Driver_Headrest_Temp__C": [20, 20, 560], "Cabin_Pass_Headrest_Temp__C": [22, 22, 560], "Cabin_Center_Vent_Temp__C": 40,
            "HVBatt_Volt_Hioki_U1__V": 400, "Coolant_Heater_Curr_Hioki_I6__A": 5, "Coolant_Heater_Power_Hioki_P6__W": 400,
            "AC_Comp_Power_Hioki_P5__W": -20, "HVBatt_Power_Hioki_P1__kW": 3, "Test_ID": "x"}
    pd.DataFrame(cols).to_csv(tmp_path / "bolt" / "62009051 Test Data.txt", sep="\t", index=False)
    monkeypatch.setattr(instrumented, "ROOT", tmp_path)
    r = instrumented.settled("Chevrolet Bolt 2020", "-7")
    assert r["heater"] == 2000 and r["compressor"] == 0 and r["cabin"] == 21 and r["good"] == pytest.approx(2 / 3)
