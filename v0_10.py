"""v0.10: what the recirculation planner recommends, and what faster switching is worth. Python v0_10.py"""
from cabin.current import LEAK, fresh_flow, run
from cabin.planner import peak, plan
from cabin.recirculation import CO2_PERSON

print("CO2 limit 1000 ppm, plain heater, town. Miles: never / button / automatic")
for outside in (-10, 0, 10, 35):
    for people in (1, 2, 3, 4):
        p = plan(outside, people=people, rh=.45, sun=850 if outside > 22 else 0)
        m = {o["name"]: o["miles"] for o in p["options"]}
        print(f"{outside:4} C, {people} people: {p['minutes']} min in 10, automatic {100 * p['share']:.0f}%, limit {p['stop']:4}"
              f"{'' if p['enough'] else ' (already broken)'} {m['none']:.0f} / {m['button']:.0f} / {m['plan']:.0f}")

print("\n0 C: how often the flap switches, CO2 kept at 1000 ppm")
for people in (1, 2):
    for cycle in (1, 2, 5, 10, 20):
        on = max(i / 1000 for i in range(1000) if peak(i / 1000 * cycle, people * CO2_PERSON, cycle) * 1e6 + 420 <= 1000)
        share = on * (1 - LEAK / fresh_flow(0))
        a, b = run(0, people=people), run(0, people=people, recirculated=share)
        print(f"{people} people, every {cycle:2} min: on {100 * on:.0f}% of the time, {b['miles']:.0f} miles, saves {100 * (1 - b['power'] / a['power']):.0f}%")
