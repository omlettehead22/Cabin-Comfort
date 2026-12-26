"""v0.3: does knowing how warm the interior is at the start fix warm trips? See docs/v0.3-test.md."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cabin import fit as v2, warmstart as v3
from cabin.i3 import DT, load_winter

trips = load_winter(sys.argv[1] if len(sys.argv) > 1 else "data/i3")
src = v3.sources(trips.values())
warm = [n for n, t in trips.items() if t.coolant0 >= 20]
cold = [n for n in trips if n not in warm]
x2 = v2.fit(3, list(trips.values())).x
xa = v3.fit(list(trips), trips, src, old_start=True)
x3 = v3.fit(list(trips), trips, src)

pred = {"v0.2": {}, "v0.3a": {}, "v0.3": {}}
for day in sorted({t.day for t in trips.values()}):
    rest = [n for n, t in trips.items() if t.day != day]
    a = v2.fit(3, [trips[n] for n in rest], x2).x
    b = v3.fit(rest, trips, src, True, xa)
    c = v3.fit(rest, trips, src, False, x3)
    for n in trips:
        if trips[n].day == day:
            pred["v0.2"][n] = v2.predict(3, a, trips[n])
            pred["v0.3a"][n] = v3.predict(b, n, trips, src, True)
            pred["v0.3"][n] = v3.predict(c, n, trips, src)
err = {m: {n: v2.rmse(p, trips[n].air) for n, p in d.items()} for m, d in pred.items()}
med = lambda m, names: float(np.median([err[m][n] for n in names]))

print(f"Leave-one-day-out median RMSE (C): {len(cold)} cold trips, {len(warm)} warm trips")
for m, d in err.items():
    print(f"  {m:<6} all {med(m, trips):.2f}   cold {med(m, cold):.2f}   warm {med(m, warm):.2f}   worst {max(d.values()):.2f}")
follow = [err["v0.3"][n] for n in ("B16", "B17", "B28")]
A, B, C = med("v0.3", warm) <= 1.5, med("v0.3", cold) <= med("v0.2", cold) + 0.1, max(follow) < 2.5
print("Pass marks:  A", "PASS" if A else "FAIL", " B", "PASS" if B else "FAIL", " C", "PASS" if C else "FAIL")
print("\nWarm trips, RMSE   v0.2  v0.3a  v0.3   mean error v0.3   starting rule")
for n in warm:
    print(f"  {n}            {err['v0.2'][n]:5.2f} {err['v0.3a'][n]:6.2f} {err['v0.3'][n]:5.2f}"
          f"        {np.mean(pred['v0.3'][n] - trips[n].air):+.2f}          {src[n][0]}")
v = np.exp(x3)
print("\nFitted v0.3:", {k: float(f"{a:.3g}") for k, a in zip(v3.KEYS, v)})
print(f"Total loss once settled: {v[1] + v[3] * v[5] / (v[3] + v[5]):.0f} W/K")

fig, axes = plt.subplots(3, 5, figsize=(16, 9), sharey=True)
for ax, n in zip(axes.ravel(), warm):
    t = trips[n]
    h = np.arange(len(t.air)) * DT / 60
    ax.plot(h, t.air, color="black", lw=1.6, label="measured cabin air")
    ax.plot(h, pred["v0.2"][n], color="#c26a00", ls=":", lw=1.8, label="v0.2")
    ax.plot(h, pred["v0.3"][n], color="#0072b2", lw=1.6, label="v0.3")
    ax.set_title(f"{n}, start from: {src[n][0]}", fontsize=9)
    ax.set_xlabel("minutes")
for ax in axes[:, 0]:
    ax.set_ylabel("degC")
for ax in axes.ravel()[len(warm):]:
    ax.axis("off")
axes[-1, -1].legend(*axes[0, 0].get_legend_handles_labels(), loc="center", frameon=False)
fig.suptitle("Trips that start warm, each predicted without using its own day")
fig.tight_layout()
fig.savefig("figures/v0.3.png", dpi=100)
