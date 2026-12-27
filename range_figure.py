"""Headline figure: city range from the current best model."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cabin.current import run
from cabin.recirculation import Cabin, share_for_co2

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 11, "xtick.labelsize": 9, "ytick.labelsize": 10, "legend.fontsize": 10, "legend.frameon": False})
q = share_for_co2(Cabin(), 1)
hot = dict(outside=35, inside=22.2, summer=True, rh=.45, sun=850)
ROWS = [("Heating and cooling off", run(22), None), ("0 °C, plain electric heater", run(0), run(0, recirculated=q)),
        ("0 °C, heat pump", run(0, heater="heat pump"), run(0, recirculated=q, heater="heat pump")),
        ("35 °C and sunny", run(**hot), run(recirculated=q, **hot))]
fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
for y, (name, fresh, recirc) in enumerate(ROWS[::-1]):
    off = recirc is None
    ax.barh(y, fresh["miles"], .55, color="#9A9A9A" if off else "#1F6FB2", label="Not recirculating" if y == 0 else None)
    end = fresh["miles"]
    if not off:
        ax.barh(y, recirc["miles"] - end, .55, left=end, color="#F2B8A0", hatch="//", edgecolor="#C4511C", lw=0,
                label=f"Added by recirculating {100*q:.0f}% of the air" if y == 0 else None)
        ax.text(end - 1.5, y, f"{end:.0f}", ha="right", va="center", color="white")
        end = recirc["miles"]
    ax.text(end + 1.5, y, f"{end:.0f}", va="center")
ax.set(yticks=range(4), yticklabels=[r[0] for r in ROWS[::-1]], xlim=(0, 130), xlabel="City range on a full battery (miles)",
       title="Calculated range, driver alone, car already warm or cool")
ax.legend(loc="upper center", bbox_to_anchor=(.4, -.2), ncols=2)
fig.savefig("figures/range.png", dpi=150)
