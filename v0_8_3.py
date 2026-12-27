"""v0.8.3: our recirculation savings beside published ones, in each study's own conditions.
The published numbers were read before this was written, so it is a comparison, not a blind test."""
from cabin.cooling import Summer, load
from cabin.recirculation import Cabin, drive, settled, share_for_co2

cab = Cabin()
steady = lambda T, q, n=1, set=22.: 100 * (1 - settled(cab, T, q, n, set)["heat"] / settled(cab, T, 0, n, set)["heat"])
trip = lambda T, q, minutes, set: 100 * (1 - drive(cab, T, q, minutes=minutes, target=set)["energy"]
                                         / drive(cab, T, 0, minutes=minutes, target=set)["energy"])


def cool(s, a, b, n=1, **k):
    f, r = (load(cab, s, q, n, **k)["total"] for q in (a, b))
    return 100 * (1 - r / f)


HEATING = [  # study, kind, share recirculated, published saving %, ours
    ("NREL 2016, Ford Focus Electric, -5 C, four people", "model", "75%", "50", steady(-5, .75, 4)),
    ("Lorenz 2015, -10 C, first 20 min", "model", "50%", "30+", trip(-10, .5, 20, 22.5)),
    ("Wei 2023, 0 C", "model checked on a car", "70%", "25", steady(0, .7)),
    ("Wei 2023, 15 C", "model checked on a car", "70%", "34", steady(15, .7)),
    ("Russi 2022, parked Nissan Leaf, one hour", "measured", "not stated; 90% assumed", "25-30", trip(5, .9, 60, 30)),
]
COOLING = [
    ("Li 2018, Toyota Prius plug-in, 34 C, no sun", "measured", "not stated; 90% assumed", "29-33", cool(Summer(33.7, .513, 0), 0, .9)),
    ("Russi 2022, parked Nissan Leaf, one hour", "measured", "not stated; 90% assumed", "20", cool(Summer(30, .5, 600), 0, .9, n=0, inside=20)),
    ("Wei 2023, 27 C", "model checked on a car", "50% to 70%", "8", cool(Summer(27, .5, 600), .5, .7)),
]
for title, rows in (("HEATING", HEATING), ("COOLING", COOLING)):
    print(f"\n{title}: energy saved\n{'study':<52}{'kind':<24}{'recirculated':<26}{'published':>10}{'ours':>7}")
    for a, b, c, d, e in rows:
        print(f"{a:<52}{b:<24}{c:<26}{d:>9}%{e:6.0f}%")

print("\nSaving for each tenth of the air recirculated, winter, settled")
for n, s, q in (("Wei 2023 at 0 C", 25, 70), ("ours", steady(0, .7), 70), ("NREL 2016", 50, 75)):
    print(f"  {n:<18}{s/q*10:4.1f}%   at our {100*share_for_co2(cab,1):.0f}% setting: {s/q*100*share_for_co2(cab,1):.0f}%")
print("\nOur savings at 0 C with CO2 held to 1000 ppm")
for n in (1, 2, 3, 4):
    q = share_for_co2(cab, n)
    print(f"  {n} people: {100*q:3.0f}% recirculated, {settled(cab,0,0,n)['heat']:5.0f} -> {settled(cab,0,q,n)['heat']:5.0f} W, saves {steady(0,q,n):3.0f}%"
          f"   (published slopes: {25/70*100*q:.0f}-{50/75*100*q:.0f}%)")
