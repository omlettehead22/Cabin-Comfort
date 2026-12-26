"""v0.4 part 2: what does recirculating cabin air save in winter, and what limits it?"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cabin.recirculation import Cabin, drive, settled, share_for_co2

base = Cabin()
print(f"Base case: 0 C outside, 22 C inside, loss {base.total_loss:.0f} W per C "
      f"({base.wall_loss:.0f} walls, rest fresh air = {base.fresh_max:.0f} L/s)\n")
print("HEADLINE: most recirculation that keeps CO2 at or below 1000 ppm")
print("people  recirculated  steady W (fresh -> recirc)  steady saving  30-min cold trip Wh  trip saving  fog margin C")
for people in (1, 2, 3, 4):
    r = share_for_co2(base, people)
    a, b = settled(base, 0, 0, people), settled(base, 0, r, people)
    A, B = drive(base, 0, 0, people), drive(base, 0, r, people)
    print(f"{people:>4}   {100*r:8.0f}%      {a['heat']:5.0f} -> {b['heat']:4.0f}           {100*(1-b['heat']/a['heat']):4.0f}%"
          f"         {A['energy']/3600:4.0f} -> {B['energy']/3600:3.0f}       {100*(1-B['energy']/A['energy']):4.0f}%"
          f"       {b['fog_margin']:+.1f}")

print("\nHow much the answer depends on what we do not know (one person, 1000 ppm, steady)")
print("total loss  wall loss  fresh L/s  recirculated  saving")
span = []
for total in (40, 75, 97):
    for wall in (25, 36, 50):
        if wall >= total:
            continue
        c = Cabin(total_loss=total, wall_loss=wall)
        r = share_for_co2(c, 1)
        s = 1 - settled(c, 0, r)["heat"] / settled(c, 0, 0)["heat"]
        span.append(s)
        print(f"{total:>7}   {wall:>8}   {c.fresh_max:8.0f}   {100*r:8.0f}%   {100*s:6.0f}%")
print(f"Range: {100*min(span):.0f}% to {100*max(span):.0f}%")

print("\nFixed recirculation settings, one person, 0 C")
print("setting  saving  CO2 ppm  fog margin C (below 0 = side glass fogs)")
for r in (0, .25, .5, .7, .8, .9, .95):
    s = settled(base, 0, r)
    print(f"{100*r:5.0f}%  {100*(1-s['heat']/settled(base,0,0)['heat']):5.0f}%  {s['co2']:6.0f}  {s['fog_margin']:+.1f}")

print("\nHeat saved in a 30-minute cold trip at the 1000 ppm setting, one person")
for To in (-10, 0, 10):
    a, b = drive(base, To, 0)["energy"], drive(base, To, share_for_co2(base, 1))["energy"]
    print(f"  {To:>4} C   {(a - b)/3600:.0f} Wh of {a/3600:.0f}")

R = np.linspace(0, .97, 98)
S = [settled(base, 0, r) for r in R]
save = 100 * (1 - np.array([s["heat"] for s in S]) / S[0]["heat"])
fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
ax[0].plot(100 * R, save, color="#0072b2", lw=2)
ax[0].set(xlabel="air recirculated (%)", ylabel="heating power saved (%)",
          title="More recirculation always saves more...", ylim=(0, 60))
for people, col in ((1, "#0072b2"), (2, "#c26a00"), (4, "#7a3e9d")):
    co2 = [settled(base, 0, r, people)["co2"] for r in R]
    ax[1].plot(100 * R, co2, color=col, lw=2)
    r = share_for_co2(base, people)
    if r > 0:
        ax[0].plot(100 * r, 100 * (1 - settled(base, 0, r, people)["heat"] / S[0]["heat"]), "o", color=col, ms=8)
        ax[0].annotate(f"limit for {people} {'person' if people == 1 else 'people'}",
                       (100 * r, 100 * (1 - settled(base, 0, r, people)["heat"] / S[0]["heat"])),
                       xytext=(8, -14), textcoords="offset points", color=col)
    k = int(np.argmax(np.array(co2) > 2300))
    ax[1].text(100 * R[k] - 1, 2330, f"{people}", color=col, ha="right", weight="bold")
ax[1].axhline(1000, color="grey", ls="--", lw=1)
ax[1].text(100, 940, "1000 ppm limit", color="grey", ha="right", va="top")
ax[1].set(xlabel="air recirculated (%)", ylabel="CO2 once settled (ppm)", ylim=(400, 2500),
          title="...but the air gets stale (lines: people in the car)")
for x in ax:
    x.spines[["top", "right"]].set_visible(False)
fig.suptitle("Calculated, not measured: BMW i3-sized cabin, 0 C outside, 22 C inside")
fig.tight_layout()
fig.savefig("figures/v0.4.png", dpi=110)
