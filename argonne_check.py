"""v0.4 part 1: climate power of a second BMW i3 while stopped, against the TUM heat loss.
Method and pass marks: docs/v0.4-test.md. Data: Argonne D3, 2014 BMW i3 BEV."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

FOLDER = Path(sys.argv[1] if len(sys.argv) > 1 else "data/argonne")
CABIN = 22.2


def stops(test, phases=(4, 5)):
    """Battery power (W) and cell temperature during stops, one row per stop."""
    d = pd.read_csv(FOLDER / f"{test} Test Data.txt", sep="\t", encoding="latin1")
    d = d[d["Phase_#"].isin(phases)]
    still = d["Dyno_Speed[mph]"].abs() < 0.1
    rows = []
    for _, g in d[still].groupby((~still).cumsum()[still]):
        t = g["Time[sec]"]
        g = g[(t >= t.iloc[0] + 3) & (t <= t.iloc[-1] - 1)]
        if len(g) >= 20:  # 2 s or more
            rows.append(((g["HV_Battery_Voltage[V]"] * g["HV_Battery_Current[A]"]).mean(),
                         g["Test_Cell_Temp[C]"].mean(), len(g) / 10))
    return np.array(rows)


def average(r):
    return np.average(r[:, 0], weights=r[:, 2]), np.average(r[:, 1], weights=r[:, 2])


if __name__ == "__main__":
    off = [average(stops(t))[0] for t in ("61505019", "61505021")]
    base = np.mean(off)
    print(f"Climate off: {off[0]:.0f} and {off[1]:.0f} W while stopped -> baseline {base:.0f} W\n")
    print("test        cell C  stops  battery W  climate W  W per C  predicted W (40/75/97)   D1    D2")
    for test, fan in (("61505044", "mid"), ("61505039", "mid"), ("61505028", "low")):
        r = stops(test)
        p, T = average(r)
        c, dT = p - base, CABIN - T
        print(f"{test} {fan}  {T:5.1f}  {len(r):4d}  {p:8.0f}  {c:9.0f}  {c/dT:7.0f}"
              f"      {40*dT:5.0f}/{75*dT:.0f}/{97*dT:.0f}      "
              f"{'PASS' if 40 <= c/dT <= 97 else 'FAIL'}  {'PASS' if abs(c/dT/75-1) <= .25 else 'FAIL'}")
        print("      per stop, W per C:", np.round((r[:, 0] - base) / (CABIN - r[:, 1])).astype(int))

    print("\nCheck added after seeing the result: the first stops are high because the car re-warms")
    print("after a pause. Phase 5 alone, once settled:")
    for test in ("61505044", "61505039", "61505028"):
        p, T = average(stops(test, (5,)))
        print(f"  {test}  {T:5.1f} C  {(p - base) / (CABIN - T):3.0f} W per C")
