"""v0.9.2: the open issues. Rules: docs/v0.9.2-test.md."""
import numpy as np
import openpyxl
from cabin.cooling import Summer, load as cooling
from cabin.i3 import DT, load_winter
from cabin.instrumented import load, settled
from cabin.recirculation import Cabin
from cabin.warmup import drive, fit
from v0_9_1 import BOLT, LEAF

yes = lambda ok: "PASS" if ok else "FAIL"


def bolt_stores():
    d = load(BOLT, "-7")
    d = d[(d["t"] >= 0) & (d["t"] <= 4127)].reset_index(drop=True)
    d = d.groupby(d.index // 10).mean()
    return fit(*[d[x].to_numpy() for x in ("t", "cell", "heater", "cabin")])


if __name__ == "__main__":
    p = bolt_stores()
    print("K1: warm-up model from the Bolt, on 23 Munich BMW i3 cold starts")
    print("  stores and links:", np.round(p, 1))
    target = {r[0][4:]: r[10] for r in openpyxl.load_workbook("data/i3/Overview.xlsx", data_only=True).active
              .iter_rows(values_only=True) if r[0] and str(r[0]).startswith("TripB")}
    trips = {n: t for n, t in load_winter("data/i3").items() if t.coolant0 < 20}
    got, said, mins = [], [], []
    for n, t in trips.items():
        goal = float(target[n]) if isinstance(target[n], (int, float)) else 22.0
        mins.append(len(t.air) * DT / 60)
        got.append(t.power.sum() * DT / 3600)
        said.append(drive(p, t.out.mean(), mins[-1], goal, t.air[0])["energy"])
    got, said = np.array(got), np.array(said)
    e = said / got - 1
    total = said.sum() / got.sum() - 1
    print(f"  {len(got)} trips, {min(mins):.0f}-{max(mins):.0f} min: median error {100*np.median(abs(e)):.0f}%, worst {100*max(e, key=abs):+.0f}%, "
          f"total {100*total:+.0f}% -> K1 {yes(np.median(abs(e)) <= .2 and abs(total) <= .1)}")

    print("\nK2: heat per degree in the last 30 minutes at 65 mph")
    ok = []
    for c, k in ((BOLT, "65 mph -7"), (BOLT, "65 mph -18"), (LEAF, "65 mph -18"), (LEAF, "65 mph -7")):
        d = load(c, k)
        d = d[(d["phase"] == 1)]
        d = d[d["t"] > d["t"].max() - 1800].mean()
        q = max(d["heater"], 0) + max(d["compressor"], 0)
        rate = q / (d["cabin"] - d["cell"])
        plain = not (c == LEAF and k == "65 mph -7")
        if plain:
            ok.append(abs(92 / rate - 1) <= .15)
        print(f"  {c:<24}{k:<12} cabin {d['cabin']:.1f} C, cell {d['cell']:.1f} C, {q:.0f} W, {rate:.0f} W per C"
              + (f", 92 is {100*(92/rate-1):+.0f}%" if plain else "  (heat pump, electricity)"))
    print(f"  K2 {yes(all(ok))}")

    print("\nK3: sun opening from the later sunny city cycle")
    area = {}
    for c in (LEAF, BOLT):
        a, b = settled(c, "sun b"), settled(c, "no sun")
        o = [cooling(Cabin(), Summer(r["cell"], r["rh"], 0), 0, inside=r["cabin"])["total"] for r in (a, b)]
        area[c] = ((a["climate"] - b["climate"]) * 2.9 - (o[0] - o[1])) / 850
        print(f"  {c:<24}{a['climate']:.0f} W with sun, {b['climate']:.0f} without, cabin {a['cabin']:.1f} and {b['cabin']:.1f} C, good data {100*a['good']:.0f}%: {area[c]:.2f} m2")
    print(f"  apart by {abs(area[LEAF]-area[BOLT]):.2f} m2 -> K3 {yes(abs(area[LEAF]-area[BOLT]) <= .5)}")

    print("\nAfter the results (exploratory)")
    print("A. Extra heat for warming the car up, measured: first 36 minutes, less what a warm car would have needed")
    from cabin.recirculation import drive as old_drive, settled as warm
    for c, k in ((BOLT, "-7"), (BOLT, "-18"), (LEAF, "-18")):
        d = load(c, k)
        d = d[(d["t"] >= 0) & (d["t"] <= 2154)]
        used = d["heater"].clip(lower=0).sum() * .5 / 3600
        loss = np.where(d["phase"] == 3, 92, 80)
        steady = (loss * (22.2 - d["cell"])).sum() * .5 / 3600
        dT = 22.2 - d["cell"].mean()
        print(f"  {c:<24}{k:<5} used {used:5.0f} Wh, warm car {steady:5.0f} Wh: {100*(used/steady-1):+.0f}%, {(used-steady)/dT:.0f} Wh per C")
    a, b = old_drive(Cabin(), 0, 0)["energy"] / 3600, warm(Cabin(), 0, 0)["heat"] / 2
    print(f"  BMW i3 (old model, 16% typical error on real trips), 0 C, 30 min: {a:.0f} against {b:.0f} Wh: {100*(a/b-1):+.0f}%, {(a-b)/22:.0f} Wh per C")
    print("B. Bolt sun opening once its reheating is counted (the heater ran during the no-sun test)")
    a, b = settled(BOLT, "sun b"), settled(BOLT, "no sun")
    o = [cooling(Cabin(), Summer(r["cell"], r["rh"], 0), 0, inside=r["cabin"])["total"] for r in (a, b)]
    q = [r["compressor"] * 2.9 - r["heater"] for r in (a, b)]
    print(f"  {(q[0] - q[1] - (o[0] - o[1])) / 850:.2f} m2, against 2.05 on the Leaf Plus")
