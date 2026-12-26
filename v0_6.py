"""v0.6: what does comfort cost in miles? Checks and assumptions: docs/v0.6-test.md."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
from argonne_check import FOLDER, average, stops
from cabin.comfort import comfort, pmv
from cabin.cooling import Summer, load
from cabin.i3 import DT, load_winter
from cabin.range import miles
from cabin.recirculation import Cabin, drive, saturation, settled, share_for_co2

BATTERY = 18500.0  # Wh, about what Argonne drew from full to empty (18.5 and 18.6 kWh)
yes = lambda ok: "PASS" if ok else "FAIL"


def cycle(test, phases):
    """Measured Wh per mile, average mph and cell temperature."""
    d = pd.read_csv(FOLDER / f"{test} Test Data.txt", sep="\t", encoding="latin1")
    d = d[d["Phase_#"].isin(phases)]
    mi = d["Dyno_Speed[mph]"].sum() * 0.1 / 3600
    wh = (d["HV_Battery_Voltage[V]"] * d["HV_Battery_Current[A]"]).sum() * 0.1 / 3600
    return wh / mi, mi / (len(d) * 0.1 / 3600), d["Test_Cell_Temp[C]"].mean()


# Part 1: heater energy per real trip
target = {r[0][4:]: r[10] for r in openpyxl.load_workbook("data/i3/Overview.xlsx", data_only=True).active
          .iter_rows(values_only=True) if r[0] and str(r[0]).startswith("TripB")}
trips = {n: t for n, t in load_winter("data/i3").items() if t.coolant0 < 20}
got, said = [], []
for n, t in trips.items():
    goal = float(target[n]) if isinstance(target[n], (int, float)) else 22.0
    got.append(t.power.sum() * DT / 3600)
    said.append(drive(Cabin(), t.out.mean(), 0, minutes=len(t.air) * DT / 60, target=goal, start=t.air[0])["energy"] / 3600)
got, said = np.array(got), np.array(said)
err = 100 * (said / got - 1)
print(f"Part 1: heater energy on {len(trips)} real cold-start trips")
print(f"  median error {np.median(abs(err)):.0f}%, worst {max(err, key=abs):+.0f}%  -> F1 {yes(np.median(abs(err)) <= 20)}")
print(f"  total {said.sum()/1000:.1f} kWh predicted, {got.sum()/1000:.1f} measured ({100*(said.sum()/got.sum()-1):+.0f}%)"
      f"  -> F2 {yes(abs(said.sum()/got.sum()-1) <= .1)}")

# Part 2: range
CITY, MPH, _ = np.mean([cycle(t, (4, 5)) for t in ("61505019", "61505021")], axis=0)
HWY, HMPH, _ = cycle("61505019", (3,))
base = np.mean([average(stops(t))[0] for t in ("61505019", "61505021")])
print(f"\nPart 2: climate off, city {CITY:.0f} Wh/mile at {MPH:.1f} mph, highway {HWY:.0f} at {HMPH:.1f} mph")
print("  cell C   measured  model   error        extra Wh/mile: climate / everything else")
ok = []
for test in ("61505028", "61505039", "61505044"):
    wh, v, T = cycle(test, (4, 5))
    model = CITY + 75 * (22.2 - T) / MPH
    clim = (average(stops(test))[0] - base) / v
    ok.append(abs(model / wh - 1) <= .15)
    print(f"  {T:5.1f}     {wh:5.0f}    {model:4.0f}    {100*(model/wh-1):+4.0f}% {yes(ok[-1])}      {clim:4.0f} / {wh-CITY-clim:.0f}"
          f"   (climate {100*clim/(wh-CITY):.0f}%)")
print(f"  F3 {yes(all(ok))}")

c, r = Cabin(), share_for_co2(Cabin(), 1)
hot = lambda q: load(c, Summer(35, .45, 850), q)["total"] / 2.9
SETTINGS = [("Climate off", 0, 0), ("0 C, fresh air", settled(c, 0, 0)["heat"], 0),
            ("0 C, 72% recirculated", settled(c, 0, r)["heat"], 1),
            ("35 C and sunny, fresh air", hot(0), 0), ("35 C and sunny, 72% recirculated", hot(r), 1)]
print("\n  settled range, driver alone       climate W   city miles   highway miles")
R = []
for name, w, _ in SETTINGS:
    R.append((miles(BATTERY, CITY, w, MPH), miles(BATTERY, HWY, w, HMPH)))
    print(f"  {name:<34}{w:7.0f}   {R[-1][0]:8.0f}   {R[-1][1]:10.0f}")

# Part 3: comfort
iso = [((22, 22, .1, 60, 1.2, .5), -.75), ((27, 27, .1, 60, 1.2, .5), .77), ((27, 27, .3, 60, 1.2, .5), .44),
       ((23.5, 25.5, .1, 60, 1.2, .5), -.01)]
print(f"\nPart 3: comfort. F4 {yes(all(abs(pmv(*a) - b) <= .1 for a, b in iso))}")
print("  Winter, 0 C outside:  thermostat C   PMV    heat W   city miles")
S = np.arange(16, 27)
rh = lambda T, q=0: min(settled(c, 0, q, target=T)["water"] / saturation(T), 1)
P = np.array([comfort(T, 0, rh(T), 1.0) for T in S])
W = np.array([settled(c, 0, 0, target=T)["heat"] for T in S])
M = np.array([miles(BATTERY, CITY, w, MPH) for w in W])
for T, p, w, m in zip(S, P, W, M):
    print(f"  {T:>34}   {p:+.2f}   {w:6.0f}   {m:7.0f}")
print(f"  One degree: {np.diff(P).mean():.2f} PMV and {-np.diff(M).mean():.1f} city miles")
a, b = comfort(22, 0, rh(22), 1.0), comfort(22, 0, rh(22, r), 1.0)
print(f"  Recirculating at 22 C: humidity {100*rh(22):.0f}% -> {100*rh(22, r):.0f}%, PMV {a:+.2f} -> {b:+.2f}")

fig, ax = plt.subplots(1, 3, figsize=(15, 4.8))
ax[0].plot([0, 2500], [0, 2500], color="grey", lw=1)
ax[0].plot(got, said, "o", color="#0072b2")
ax[0].set(xlim=(0, 2500), ylim=(0, 2500), xlabel="measured heater energy (Wh)", ylabel="predicted (Wh)",
          title="Real cold-start trips: predicted against measured")
labels = ["climate\noff", "0 C\nfresh", "0 C\nrecirc", "35 C\nfresh", "35 C\nrecirc"]
col = ["#8a8a8a", "#0072b2", "#56b4e9", "#c26a00", "#f0a860"]
bars = ax[1].bar(labels, [x[0] for x in R], color=col)
ax[1].bar_label(bars, fmt="%.0f")
ax[1].set(ylabel="city range (miles)", title="Calculated range, driver alone")
ax[2].plot(M, P, "-o", color="#0072b2")
for T, p, m in zip(S, P, M):
    if T % 2 == 0:
        ax[2].annotate(f"{T} C", (m, p), xytext=(7, 3), textcoords="offset points")
ax[2].axhspan(-.5, .5, color="#009e73", alpha=.15)
ax[2].text(M.max(), .4, "comfortable", color="#00785a", ha="right", va="top")
ax[2].set(xlabel="city range (miles)", ylabel="comfort, PMV (0 = neutral)", title="0 C outside: comfort against range")
for x in ax:
    x.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/v0.6.png", dpi=110)
