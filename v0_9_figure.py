"""Figure for v0.9."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cabin.instrumented import load, simulate
from cabin.recirculation import Cabin
from cabin.warmup import cabin_air, fit
from v0_9_1 import BOLT, PAIRS, phase

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 11, "xtick.labelsize": 9, "ytick.labelsize": 10, "legend.fontsize": 10, "legend.frameon": False})
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.6), layout="constrained")
for y, (c, k) in enumerate(PAIRS[:3][::-1]):
    early, late = phase(c, k, 5)["rate"], phase(c, k + " b", 7)["rate"]
    a.plot([late, early], [y, y], color="#BBBBBB", lw=2, zorder=1)
    a.plot(early, y, "s", ms=9, color="#C4511C", label="About an hour in" if y == 0 else None)
    a.plot(late, y, "o", ms=9, color="#1F6FB2", label="Later the same day" if y == 0 else None)
a.axvline(75, color="#6B6B6B", ls="--", lw=1.2, zorder=0, label="Our model's 75 W")
a.set(yticks=range(3), yticklabels=[f"{c.rsplit(' ', 1)[0].split(' ', 1)[1]}, {k.replace('-', '−')} °C" for c, k in PAIRS[:3][::-1]],
      ylim=(-.6, 2.6), xlim=(0, 120), xlabel="Heat needed (W per °C above outside)", title="Town driving: cars were not warm after an hour")
a.grid(axis="x", color="#E6E6E6", lw=.8)
a.legend(loc="upper center", bbox_to_anchor=(.4, -.17), ncols=3, columnspacing=1, handletextpad=.4)


def series(k):
    d = load(BOLT, k)
    return d[(d["t"] >= 0) & (d["t"] <= 4127)].reset_index(drop=True)


get = lambda d: [d[x].to_numpy() for x in ("t", "cell", "heater", "cabin")]
d = series("-18")
s = d.groupby(d.index // 10).mean()
w = series("-7")
p = fit(*get(w.groupby(w.index // 10).mean()))
b.plot(d["t"] / 60, simulate(Cabin(), d, d["heater"]), color="#6B6B6B", ls="--", lw=1.4, label="Old model")
b.plot(s["t"] / 60, cabin_air(p, s["t"].to_numpy(), s["cell"].to_numpy(), s["heater"].to_numpy(), s["cabin"].iloc[0]),
       color="#1F6FB2", lw=2, label="New model, fitted at −7 °C")
b.plot(d["t"] / 60, d["cabin"], color="#222222", lw=2, label="Measured")
b.set(xlabel="Minutes since start", ylabel="Cabin air (°C)", title="Chevrolet Bolt at −18 °C", xlim=(0, 69))
b.grid(axis="y", color="#E6E6E6", lw=.8)
b.legend(loc="upper center", bbox_to_anchor=(.45, -.17), ncols=3, columnspacing=1, handletextpad=.5)
fig.savefig("figures/v0.9.png", dpi=150)
