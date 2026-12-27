"""v0.8: do the BMW i3 numbers hold for other electric cars? See docs/v0.8-test.md."""
import numpy as np
from cabin.cars import CARS, SETPOINT, climate
from cabin.cooling import Summer, load
from cabin.recirculation import Cabin

yes = lambda ok: "PASS" if ok else "FAIL"
new = [c for c in CARS if c != "BMW i3 2014"]


def rate(c, cond="cold"):
    r = climate(c, cond)
    return r and r["power"] / (SETPOINT - r["temp"])


print("Cold, settled city driving: electricity used by climate control")
print(f"{'car':<32}{'heater':<17}{'cell C':>7}{'base W':>8}{'climate W':>11}{'lowest-highest stop':>21}{'W per C':>9}{'75 is off by':>14}")
hits = []
for c in CARS:
    r = climate(c, "cold")
    k = rate(c)
    err = 75 / k - 1
    if c in new:
        hits.append(abs(err) <= .25)
    print(f"{c:<32}{CARS[c][1]:<17}{r['temp']:7.1f}{r['base']:8.0f}{r['power']:11.0f}{r['low']:12.0f}-{r['high']:<8.0f}{k:9.0f}{100*err:+13.0f}%")
print(f"H1: within 25% for {sum(hits)} of 6 -> {yes(sum(hits) >= 4)}")
for c in CARS:
    if climate(c, "very cold"):
        r = climate(c, "very cold")
        print(f"  very cold: {c:<30} {r['temp']:6.1f} C {r['power']:6.0f} W {rate(c, 'very cold'):5.0f} W per C")


def leave_one_out(cars):
    k = {c: rate(c) for c in cars}
    return {c: np.median([v for d, v in k.items() if d != c]) / k[c] - 1 for c in cars}


e = leave_one_out(list(CARS))
med = np.median(np.abs(list(e.values())))
print(f"\nH2: predict each car from the rest: median error {100*med:.0f}%, worst {100*max(map(abs, e.values())):.0f}% -> {yes(med <= .2)}")
for kind in ("heat pump", "electric heater"):
    g = [c for c in CARS if CARS[c][1] == kind]
    e2 = leave_one_out(g)
    print(f"  {kind:<16} {len(g)} cars, median {np.median([rate(c) for c in g]):.0f} W per C "
          f"({min(rate(c) for c in g):.0f}-{max(rate(c) for c in g):.0f}); within-group error {100*np.median(np.abs(list(e2.values()))):.0f}%")

print("\nHot lab, 850 W/m2 of lamps: cooling electricity")
print(f"{'car':<32}{'cell C':>7}{'RH':>6}{'measured W':>12}{'predicted W':>13}{'error':>8}")
hot = []
for c in CARS:
    r = climate(c, "hot")
    p = load(Cabin(), Summer(r["temp"], r["rh"], 850), 0)["total"] / 2.9
    err = p / r["power"] - 1
    if c in new:
        hot.append(abs(err) <= .3)
    print(f"{c:<32}{r['temp']:7.1f}{100*r['rh']:5.0f}%{r['power']:12.0f}{p:13.0f}{100*err:+7.0f}%")
print(f"H3: within 30% for {sum(hot)} of 6 -> {yes(sum(hot) >= 4)}")
