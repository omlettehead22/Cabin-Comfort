"""Figure for v0.8.3: published recirculation savings beside ours."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from v0_8_3 import COOLING, HEATING

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "axes.titlesize": 11, "xtick.labelsize": 9, "ytick.labelsize": 10, "legend.fontsize": 10, "legend.frameon": False})
fig, axes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True, layout="constrained", height_ratios=(5, 3))
for ax, rows, title in zip(axes, (HEATING, COOLING), ("Heating: published results fall on both sides of ours",
                                                       "Cooling: ours is about twice what two real cars saved")):
    for y, (study, kind, share, pub, ours) in enumerate(reversed(rows)):
        lo, hi = (float(x) for x in (pub.strip("+").split("-") * 2)[:2])
        measured = kind == "measured"
        ax.plot([lo, hi], [y, y], color="#C4511C", lw=4, solid_capstyle="round")
        ax.plot((lo + hi) / 2, y, "s", ms=9, color="#C4511C" if measured else "white", mec="#C4511C", mew=1.6)
        ax.plot(ours, y, "o", ms=9, color="#1F6FB2")
    ax.set(yticks=range(len(rows)), ylim=(-.6, len(rows) - .4), xlim=(0, 75), title=title,
           yticklabels=[f"{r[0]}\n{r[2]} recirculated" for r in reversed(rows)])
    ax.grid(axis="x", color="#E6E6E6", lw=.8); ax.set_axisbelow(True)
axes[1].set_xlabel("Energy saved by recirculating (%)")
key = [plt.Line2D([], [], ls="", marker="s", ms=9, color="#C4511C", label="Published, measured on a car"),
       plt.Line2D([], [], ls="", marker="s", ms=9, color="white", mec="#C4511C", mew=1.6, label="Published, from a model"),
       plt.Line2D([], [], ls="", marker="o", ms=9, color="#1F6FB2", label="Ours, same conditions")]
fig.legend(handles=key, loc="outside lower center", ncols=3)
fig.savefig("figures/v0.8.3.png", dpi=150)
