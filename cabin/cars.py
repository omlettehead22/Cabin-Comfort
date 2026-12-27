"""Climate power of Argonne-tested electric cars, from battery power while stopped."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("data/argonne_cars")
# name: heater, {condition: [(test, phase)]}. Phase = last part of the second city cycle.
CARS = {
    "Nissan Leaf SV 2013": ("leaf13", "heat pump", {"off": [("61403013", 2)], "cold": [("61403063", 2)], "hot": [("61403023", 2)]}),
    "Kia Soul EV 2015": ("soul", "heat pump", {"off": [("61506042", 5)], "cold": [("61506048", 5)], "hot": [("61506052", 5)]}),
    "VW e-Golf 2015": ("egolf", "heat pump", {"off": [("61511009", 5)], "cold": [("61511017", 5)], "very cold": [("61511020", 5)], "hot": [("61511013", 5)]}),
    "Ford Focus Electric 2013": ("focus", "electric heater", {"off": [("61408014", 2)], "cold": [("61408020", 2)], "hot": [("61408024", 2)]}),
    "Chevrolet Spark EV 2015": ("spark", "electric heater", {"off": [("61508013", 5)], "cold": [("61508024", 5), ("61508026", 5)], "hot": [("61508017", 5)]}),
    "Mercedes B-Class Electric 2015": ("bclass", "electric heater", {"off": [("61512013", 5), ("61512031", 5)], "cold": [("61512021", 5)], "very cold": [("61512023", 5)], "hot": [("61512017", 5)]}),
    "BMW i3 2014": ("i3", "heat pump", {"off": [("61505019", 5), ("61505021", 5)], "cold": [("61505039", 5)], "very cold": [("61505044", 5)], "hot": [("61505024", 5)]}),
}
SETPOINT = 22.2


def stops(folder, test, phase):
    """One row per stop: mean battery power (W), cell temperature, humidity (0-1), seconds."""
    d = pd.read_csv(ROOT / folder / f"{test} Test Data.txt", sep="\t", encoding="latin1")
    d = d[d["Phase_#"] == phase]
    still = d["Dyno_Speed[mph]"].abs() < 0.1
    rows = []
    for _, g in d[still].groupby((~still).cumsum()[still]):
        t = g["Time[sec]"]
        g = g[(t >= t.iloc[0] + 3) & (t <= t.iloc[-1] - 1)]
        if len(g) >= 20:
            p = g["HV_Battery_Voltage[V]"] * g["HV_Battery_Current[A]"]
            rows.append((p.mean(), g["Test_Cell_Temp[C]"].mean(), g["Test_Cell_RH[%]"].mean() / 100, len(g) / 10))
    return np.array(rows)


def climate(car, condition):
    """Climate power (W), cell temperature, humidity and per-stop spread for one condition."""
    folder, _, tests = CARS[car]
    if condition not in tests:
        return None
    mean = lambda c: np.vstack([stops(folder, *t) for t in tests[c]])
    off, on = mean("off"), mean(condition)
    w = on[:, 3]
    base = np.average(off[:, 0], weights=off[:, 3])
    return dict(power=np.average(on[:, 0], weights=w) - base, base=base, temp=np.average(on[:, 1], weights=w),
                rh=np.average(on[:, 2], weights=w), low=on[:, 0].min() - base, high=on[:, 0].max() - base, n=len(on))
