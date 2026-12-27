"""Figure for v0.8."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cabin.cars import CARS, SETPOINT, climate
from cabin.cooling import Summer, load
from cabin.recirculation import Cabin

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 11, "xtick.labelsize": 9, "ytick.labelsize": 10, "legend.fontsize": 10, "legend.frameon": False})
STYLE = {"heat pump": ("#1F6FB2", "o", "Heat pump"), "electric heater": ("#C4511C", "s", "Plain electric heater")}
cold = {n: climate(n, "cold") for n in CARS}
rate = {n: r["power"] / (SETPOINT - r["temp"]) for n, r in cold.items()}
order = sorted(CARS, key=lambda n: rate[n])
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, layout="constrained")
seen = set()
for y, n in enumerate(order):
    color, marker, label = STYLE[CARS[n][1]]
    a.plot(rate[n], y, marker, color=color, ms=9, label=None if label in seen else label)
    seen.add(label)
    r = climate(n, "hot")
    p = load(Cabin(), Summer(r["temp"], r["rh"], 850), 0)["total"] / 2.9
    b.plot([r["power"], p], [y, y], color="#BBBBBB", lw=2, zorder=1)
    b.plot(r["power"], y, "o", color="#222222", ms=8, label="Measured" if y == 0 else None)
    b.plot(p, y, "D", color="white", mec="#222222", ms=8, label="Predicted, nothing tuned" if y == 0 else None)
a.axvline(75, color="#6B6B6B", ls="--", lw=1.2, zorder=0, label="Our model's 75 W")
a.set(yticks=range(len(order)), yticklabels=order, xlim=(0, 125), ylim=(-.6, len(order) - .4),
      xlabel="Electricity for heating (W per °C below 22 °C)", title="Heating at -7 °C: depends on the heater")
b.set(xlim=(0, 1100), xlabel="Electricity for cooling (W)", title="Cooling at 33 °C in strong lamps: roughly right")
for ax in (a, b):
    ax.grid(axis="x", color="#E6E6E6", lw=.8); ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(.45, -.17), ncols=2, columnspacing=1.2)
fig.savefig("figures/v0.8.png", dpi=150)
