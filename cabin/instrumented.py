"""Argonne's 2019 Leaf Plus and 2020 Bolt: cabin temperature, and heater and compressor power each on its own meter."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("data/v09")
TESTS = {  # condition: (test, settled phase). "b" is a second set of cycles later the same day.
    "Nissan Leaf Plus 2019": ("leaf", {"mild": ("62008001", 5), "-7": ("62008029", 5), "-18": ("62008040", 5),
        "sun": ("62008020", 5), "no sun": ("62008028", 5), "-7 b": ("62008031", 7), "-18 b": ("62008042", 7),
        "sun b": ("62008025", 2), "65 mph -7": ("62008030", 1), "65 mph -18": ("62008041", 1)}),
    "Chevrolet Bolt 2020": ("bolt", {"mild": ("62009019", 5), "-7": ("62009051", 5), "-18": ("62009059", 5),
        "sun": ("62009040", 5), "no sun": ("62009050", 5), "-7 b": ("62009053", 7), "-18 b": ("62009061", 7),
        "sun b": ("62009047", 2), "65 mph -7": ("62009052", 1), "65 mph -18": ("62009060", 1)}),
}


def load(car, condition):
    """2 Hz table: t (s), phase, mph, cell (C), rh (0-1), cabin (C), vent (C), heater (W), compressor (W), battery (W)."""
    folder, tests = TESTS[car]
    d = pd.read_csv(ROOT / folder / f"{tests[condition][0]} Test Data.txt", sep="\t", encoding="latin1", low_memory=False)
    d = d.drop(columns="Test_ID", errors="ignore").apply(pd.to_numeric, errors="coerce")
    seat = d[["Cabin_Driver_Headrest_Temp__C", "Cabin_Pass_Headrest_Temp__C"]]
    out = pd.DataFrame(dict(t=d["Time[s]_RawFacilities"], phase=d["Exhaust_Bag"], mph=d["Dyno_Spd[mph]"].abs(),
                            cell=d["Cell_Temp[C]"], rh=d["Cell_RH[%]"] / 100, cabin=seat.mean(axis=1),
                            vent=d["Cabin_Center_Vent_Temp__C"]))
    if folder == "leaf":
        out["heater"], out["compressor"] = d["PTC_Power_CALC__W"], d["AC_Comp_Power_CALC__W"]
        out["battery"] = 1000 * d["PDM_Power_Hioki_P1__kW"]  # does not include the electric heater
    else:
        volts = d["HVBatt_Volt_Hioki_U1__V"]
        # The heater's power channel reads 5.0 times too low in every cold test; current x voltage agrees with battery power.
        out["heater"], out["compressor"] = d["Coolant_Heater_Curr_Hioki_I6__A"] * volts, d["AC_Comp_Power_Hioki_P5__W"]
        out["battery"] = 1000 * d["HVBatt_Power_Hioki_P1__kW"]
    out["ok"] = seat.max(axis=1) < 60  # the Bolt's recorder failed part-way through its sunny test
    return out


def settled(car, condition):
    """Means over the settled phase, using good rows only; 'good' is the fraction of rows kept."""
    d = load(car, condition)
    d = d[d["phase"] == TESTS[car][1][condition][1]]
    m = d[d["ok"]].mean()
    return dict(cell=m["cell"], rh=m["rh"], cabin=m["cabin"], vent=m["vent"], heater=max(m["heater"], 0),
                compressor=max(m["compressor"], 0), climate=max(m["heater"], 0) + max(m["compressor"], 0), good=d["ok"].mean())


def simulate(cabin, d, heat):
    """Cabin air temperature from measured heat, with the v0.4 two-part model (air and interior)."""
    dt, n = float(np.median(np.diff(d["t"]))), len(d)
    out, q = d["cell"].to_numpy(), np.asarray(heat)
    air = np.empty(n)
    air[0] = inn = d["cabin"].iloc[0]
    k1, k2, g, loss = cabin.air_c / dt, cabin.interior_c / dt, cabin.interior_ua, cabin.total_loss
    m = g / (k2 + g)
    for k in range(1, n):
        c = k2 * inn / (k2 + g)
        air[k] = (k1 * air[k - 1] + q[k] + loss * out[k] + g * c) / (k1 + loss + g * (1 - m))
        inn = c + m * air[k]
    return air
