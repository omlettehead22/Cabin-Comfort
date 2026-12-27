"""v0.8.2: does choosing the heater type help? Checked on cars already seen in v0.8, so not a blind test."""
from cabin.cars import CARS, SETPOINT, climate
from cabin.heaters import HEATERS, electricity
from cabin.range import miles
from cabin.recirculation import Cabin, settled, share_for_co2

KEY = {"electric heater": "electric", "heat pump": "heat pump"}
print("Heating electricity, 75 W of heat per C, before and after choosing the heater")
print(f"{'car':<32}{'cell C':>7}{'measured W':>12}{'one heater for all':>20}{'heater chosen':>15}")
for cond in ("cold", "very cold"):
    old, new = [], []
    for c, (_, kind, tests) in CARS.items():
        if cond in tests:
            r = climate(c, cond)
            heat = 75 * (SETPOINT - r["temp"])
            old.append(heat / r["power"] - 1)
            new.append(electricity(heat, KEY[kind], r["temp"]) / r["power"] - 1)
            print(f"{c:<32}{r['temp']:7.1f}{r['power']:12.0f}{100*old[-1]:+19.0f}%{100*new[-1]:+14.0f}%")
    ok = lambda e: sum(abs(x) <= .25 for x in e)
    med = lambda e: sorted(abs(x) for x in e)[len(e) // 2]
    print(f"  {cond}: within 25%: {ok(old)} -> {ok(new)} of {len(old)}; "
          + (f"median error {100*med(old):.0f}% -> {100*med(new):.0f}%" if cond == "cold" else ""))

print("\nCity range at 0 C, driver alone (i3 battery and driving energy)")
cab = Cabin()
r = share_for_co2(cab, 1)
for key, name in HEATERS.items():
    for label, q in (("fresh air", 0), (f"{100*r:.0f}% recirculated", r)):
        h = settled(cab, 0, q)["heat"]
        w = electricity(h, key, 0)
        span = "" if key == "electric" else "  (" + " to ".join(
            f"{miles(18500, 155.55576836979498, electricity(h, key, 0, k), 19.516443233695348):.0f}" for k in ("low", "high")) + ")"
        print(f"  {name:<32}{label:<20}{w:6.0f} W  {miles(18500, 155.55576836979498, w, 19.516443233695348):5.0f} miles{span}")
