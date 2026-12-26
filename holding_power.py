"""How much heat does the cabin need just to stay warm, and does it change from trip to trip?
Last 10 minutes of every winter trip of 25 minutes or more. Exploratory: done after v0.3 failed."""
import sys
import numpy as np
from cabin.i3 import DT, load_winter

n = int(600 / DT)
rows = []
for t in load_winter(sys.argv[1] if len(sys.argv) > 1 else "data/i3").values():
    if len(t.air) * DT < 1500:
        continue
    gap = (t.air[-n:] - t.out[-n:]).mean()
    drift = t.air[-n // 2:].mean() - t.air[-n:-n // 2].mean()
    rows.append((t.name, t.power[-n:].mean(), gap, t.power[-n:].mean() / gap, t.speed[-n:].mean(), drift, t.weather))
print("trip   heater W   air-outside C   W per C   km/h   drift C   weather")
for r in rows:
    print(f"{r[0]}   {r[1]:7.0f}   {r[2]:12.1f}   {r[3]:7.0f}   {r[4]:4.0f}   {r[5]:+6.1f}   {r[6]}")
w = np.array([r[3] for r in rows])
print(f"\n{len(w)} trips: median {np.median(w):.0f}, middle half {np.percentile(w,25):.0f}-{np.percentile(w,75):.0f}, "
      f"range {w.min():.0f}-{w.max():.0f} W per C")
print(f"Correlation with speed: {np.corrcoef(w, [r[4] for r in rows])[0,1]:+.2f}")
