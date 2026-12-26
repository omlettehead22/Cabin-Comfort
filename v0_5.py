"""v0.5: summer cooling, checked against a BMW i3 in a hot lab, then fresh air against recirculation."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from argonne_check import average, stops
from cabin.cooling import Summer, load
from cabin.recirculation import Cabin, share_for_co2

CENTRAL = dict(total=75, aperture=1.0, cop=2.9)
LOW, HIGH = dict(total=40, aperture=0.7, cop=3.5), dict(total=97, aperture=1.5, cop=2.0)


def electric(s, p, r=0.0):
    return load(Cabin(total_loss=p["total"]), s, r, aperture=p["aperture"])["total"] / p["cop"]


base = np.mean([average(stops(t))[0] for t in ("61505019", "61505021")])
rows = stops("61505024", (5,))
power, cell = average(rows)
climate = power - base
lab = Summer(cell, 0.48, 850)  # humidity from Argonne's table for this cycle
c, lo, hi = (electric(lab, p) for p in (CENTRAL, LOW, HIGH))
print(f"Hot lab: {cell:.1f} C, 850 W/m2. Battery {power:.0f} W while stopped, less {base:.0f} W baseline "
      f"= {climate:.0f} W climate")
print("  each stop:", np.round(rows[:, 0] - base).astype(int))
print(f"Predicted electricity: {c:.0f} W central ({lo:.0f} to {hi:.0f})")
print(f"E1 inside range: {'PASS' if lo <= climate <= hi else 'FAIL'}")
print(f"E2 within 30% of central: {'PASS' if abs(climate/c - 1) <= .3 else 'FAIL'} ({100*(climate/c-1):+.0f}%)")
q = load(Cabin(), Summer(40, .4, 850), 0)
share = {"sun": q["sun"], "fresh air": q["fresh"] + q["moisture"], "walls": q["walls"]}
print("At 40 C:", ", ".join(f"{k} {100*v/q['total']:.0f}%" for k, v in share.items()),
      "-> E3", "PASS" if all(.20 <= v / q["total"] <= .47 for v in share.values()) else "FAIL")

CASES = [("Mild", Summer(26, .5, 600)), ("Humid", Summer(32, .75, 600)), ("Hot", Summer(35, .45, 850)),
         ("Hot-dry", Summer(42, .2, 850))]
print("\nRecirculating as much as 1000 ppm CO2 allows (central values)")
print("case      C   RH   load W fresh air   saving: 1 person  2 people   range, 1 person")
for name, s in CASES:
    f = []
    for n in (1, 2):
        cab = Cabin()
        a, b = (load(cab, s, r, n)["total"] for r in (0, share_for_co2(cab, n)))
        f.append(100 * (1 - b / a))
    span = []
    for total in (40, 75, 97):
        for wall in (25, 36, 50):
            for ap in (.7, 1, 1.5):
                if wall < total:
                    cab = Cabin(total_loss=total, wall_loss=wall)
                    a, b = (load(cab, s, r, aperture=ap)["total"] for r in (0, share_for_co2(cab, 1)))
                    span.append(100 * (1 - b / a))
    print(f"{name:<8} {s.outside:>3} {100*s.rh:>3.0f}%   {load(Cabin(), s, 0)['total']:>8.0f}"
          f"            {f[0]:>10.0f}% {f[1]:>9.0f}%      {min(span):.0f}% to {max(span):.0f}%")

print("\nWhen does recirculating backfire? Sunny (600 W/m2), 50% humidity, one person")
T = np.arange(12, 43)
r = share_for_co2(Cabin(), 1)
extra = [load(Cabin(), Summer(t, .5, 600), r)["total"] - load(Cabin(), Summer(t, .5, 600), 0)["total"] for t in T]
print(f"  It adds to the cooling load below about {T[np.argmax(np.array(extra) < 0)]} C outside.")

fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
parts = [("walls", "#8a8a8a"), ("sun", "#e0a100"), ("people", "#7a3e9d"), ("fresh", "#0072b2"), ("moisture", "#56b4e9")]
names = dict(walls="walls and glass", sun="sun", people="driver", fresh="fresh air: heat", moisture="fresh air: moisture")
for i, (name, s) in enumerate(CASES):
    for j, q in enumerate((load(Cabin(), s, 0), load(Cabin(), s, r))):
        bottom = 0
        for k, col in parts:
            ax[0].bar(i + (j - .5) * .38, q[k], .34, bottom=bottom, color=col, label=names[k] if i + j == 0 else None)
            bottom += q[k]
        ax[0].text(i + (j - .5) * .38, bottom + 40, ("fresh", "recirc")[j], ha="center", fontsize=8)
ax[0].set_xticks(range(len(CASES)), [f"{n}\n{s.outside} C, {100*s.rh:.0f}% RH" for n, s in CASES])
ax[0].set(ylabel="heat to remove (W)", title="Recirculation only shrinks the blue parts")
ax[0].legend(frameon=False, fontsize=8, loc="upper left")
ax[1].errorbar([0], [c], yerr=[[c - lo], [hi - c]], fmt="o", color="#0072b2", capsize=6, ms=8)
ax[1].plot([1], [climate], "s", color="black", ms=9)
ax[1].text(.08, c, f"{c:.0f} W", va="center", color="#0072b2"); ax[1].text(1.08, climate, f"{climate:.0f} W", va="center")
ax[1].set_xticks([0, 1], ["predicted\n(with range)", "measured\n(Argonne i3)"])
ax[1].set(xlim=(-.5, 1.6), ylim=(0, None), ylabel="electricity for cooling (W)", title=f"Check: hot lab, {cell:.0f} C with sun lamps")
for x in ax:
    x.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/v0.5.png", dpi=110)
