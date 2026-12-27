"""v0.9.1: why v0.9's checks failed. Everything here was done after seeing the results, so it is exploratory."""
import numpy as np
from cabin.cars import CARS, climate
from cabin.cooling import Summer, load as cooling
from cabin.instrumented import load
from cabin.recirculation import Cabin
from cabin.warmup import fit, typical_error

BOLT, LEAF = "Chevrolet Bolt 2020", "Nissan Leaf Plus 2019"


def phase(car, k, p):
    d = load(car, k)
    d = d[(d["phase"] == p) & d["ok"]]
    q = d["heater"].clip(lower=0).mean() + d["compressor"].clip(lower=0).mean()
    return dict(q=q, cabin=d["cabin"].mean(), cell=d["cell"].mean(), rh=d["rh"].mean(), rate=q / (d["cabin"].mean() - d["cell"].mean()),
                drift=np.polyfit(d["t"], d["cabin"], 1)[0] * 600, rows=len(d))


PAIRS = [(BOLT, "-7"), (BOLT, "-18"), (LEAF, "-18"), (LEAF, "-7")]
if __name__ == "__main__":
    print("1. Heating per degree in town: about an hour in, against later the same day (W per C, measured cabin)")
    for c, k in PAIRS:
        a, b = phase(c, k, 5), phase(c, k + " b", 7)
        note = "electricity, heat pump running" if (c, k) == (LEAF, "-7") else "heat"
        print(f"  {c:<24}{k:<5}{a['rate']:5.0f} (cabin rising {a['drift']:+.1f} C per 10 min) -> {b['rate']:3.0f} ({b['drift']:+.1f})   {note}")
    print("  On the highway, later the same day:", ", ".join(f"{c.split()[1]} {k} {phase(c, k + ' b', 5)['rate']:.0f}" for c, k in PAIRS[:3]))
    fair = [phase(c, k + " b", 7)["rate"] for c, k in PAIRS[:3]]
    print(f"  Fully warm in town: {min(fair):.0f}-{max(fair):.0f} W per C. Heat pump at -7 C: about "
          f"{np.mean(fair) / phase(LEAF, '-7 b', 7)['rate']:.1f} units of heat per unit of electricity (we assumed 1.6)")

    print("\n2. Warm-up model fitted on one cold test (first 69 minutes), used on the others: typical error, C")
    D = {}
    for c, k in PAIRS[:3]:
        d = load(c, k)
        d = d[(d["t"] >= 0) & (d["t"] <= 4127)].reset_index(drop=True)
        d = d.groupby(d.index // 10).mean()
        D[c, k] = [d[x].to_numpy() for x in ("t", "cell", "heater", "cabin")]
    print(f"  {'fitted on':<30}{'stores, kJ per C':<24}" + "".join(f"{c.split()[1]} {k:<8}" for c, k in D))
    for x in D:
        p = fit(*D[x])
        print(f"  {x[0] + ' ' + x[1]:<30}interior {p[0]:4.0f}, heater {p[2]:3.0f}  " + "".join(f"{typical_error(p, *D[y]):<12.1f}" for y in D))

    print("\n3. Sun opening, lamps on minus lamps off, same phase of the day (m2, at 2.9 units of cooling per unit of electricity)")
    for c in (LEAF, BOLT):
        for p, name in ((2, "first city"), (3, "highway"), (4, "second city, start"), (5, "second city, end")):
            a, b = phase(c, "sun", p), phase(c, "no sun", p)
            if a["rows"] < 500:
                print(f"  {c:<24}{name:<20} not enough good data")
                continue
            o = [cooling(Cabin(), Summer(r["cell"], r["rh"], 0), 0, inside=r["cabin"])["total"] for r in (a, b)]
            print(f"  {c:<24}{name:<20}{((a['q'] - b['q']) * 2.9 - (o[0] - o[1])) / 850:5.2f}   cabin {a['cabin']:.1f} and {b['cabin']:.1f} C")

    print("\n4. Would a bigger sun opening help on v0.8's seven cars, which it was not taken from?")
    for area in (1.0, 2.06):
        e = [cooling(Cabin(), Summer(r["temp"], r["rh"], 850), 0, aperture=area)["total"] / 2.9 / r["power"] - 1 for r in (climate(c, "hot") for c in CARS)]
        print(f"  {area:.2f} m2: median error {100*np.median(np.abs(e)):.0f}%, from {100*min(e):+.0f}% to {100*max(e):+.0f}%")
