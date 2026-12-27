"""How much air should you recirculate? The most that keeps CO2 and window fogging within limits.
planner/index.html is a copy of this; tests/test_planner.py checks that both agree."""
import math
from cabin.current import BATTERY, DRIVE, FRESH, GLASS, LEAK, WALLS, WINTER_SAVING, fresh_flow, run
from cabin.heaters import electricity
from cabin.range import miles
from cabin.recirculation import (CO2_OUTSIDE, CO2_PERSON, OUTSIDE_RH, PERSON_HEAT, WATER_PERSON, dew_point,
                                 glass_temperature, saturation)

FOG_SAFETY = 2.0     # C the windscreen must stay above the dew point
CABIN_AIR = 3000.0   # litres
RECOVERY = 0.69      # share of the air's heat a heat exchanger recovered, net of its fans, in a truck cab (Dvorak 2025)
WORTH_IT = 0.1       # miles; below this saving the answer is not to recirculate
MOST = 1 - LEAK / fresh_flow(0)


def fog_margin(outside, inside, added_water):
    """Windscreen minus dew point (C). added_water: g per kg on top of the outside air."""
    return float(glass_temperature(outside, inside, GLASS) - dew_point(OUTSIDE_RH * saturation(outside) + added_water))


def water_allowed(outside, inside):
    """Water the cabin may add to the outside air before the glass gets too close to fogging, g per kg."""
    return float(saturation(glass_temperature(outside, inside, GLASS) - FOG_SAFETY) - OUTSIDE_RH * saturation(outside))


def peak(on, source, cycle=10):
    """Highest level of something people breathe out, per unit of source, with the button on for `on` minutes in every `cycle`."""
    low, high = LEAK, fresh_flow(0)
    a, b = math.exp(-low * on * 60 / CABIN_AIR), math.exp(-high * (cycle - on) * 60 / CABIN_AIR)
    start_of_off = (source / low * (1 - a) + a * source / high * (1 - b)) / (1 - a * b)
    return start_of_off if on else source / high


def plan(outside, inside=22.0, people=1, road="city", heater="electric", limit=1000, rh=0.5, sun=0.0):
    summer = outside > inside
    k = dict(outside=outside, inside=inside, summer=summer, people=people, road=road, heater=heater, rh=rh, sun=sun)
    needs = {"co2": people * CO2_PERSON / ((limit - CO2_OUTSIDE) * 1e-6), "leak": LEAK}
    if not summer:
        room = water_allowed(outside, inside)
        needs["fog"] = people * WATER_PERSON / (room * 1.2e-3) if room > 0 else math.inf
    stop = max(needs, key=needs.get)
    enough = needs[stop] <= fresh_flow(0) + 1e-9
    share = min(max(0.0, 1 - needs[stop] / fresh_flow(0)), MOST)
    if share and run(recirculated=share, **k)["miles"] - run(**k)["miles"] < WORTH_IT:
        share, stop = 0.0, "no gain"

    def option(name, r, co2, water):
        return dict(name=name, share=r, miles=run(recirculated=r, **k)["miles"], co2=co2,
                    fog=None if summer else fog_margin(outside, inside, water))

    steady = lambda name, r: option(name, r, CO2_OUTSIDE + people * CO2_PERSON / fresh_flow(r) * 1e6,
                                    people * WATER_PERSON / (fresh_flow(r) * 1.2e-3))
    minutes = 0
    for m in range(1, 11 if share else 1):
        fits = peak(m, people * CO2_PERSON) * 1e6 + CO2_OUTSIDE <= limit
        if fits and not summer:
            fits = peak(m, people * WATER_PERSON) / 1.2e-3 <= water_allowed(outside, inside)
        if not fits:
            break
        minutes = m
    average = (minutes * LEAK + (10 - minutes) * fresh_flow(0)) / 10
    options = [steady("none", 0.0),
               option("button", 1 - average / fresh_flow(0), CO2_OUTSIDE + peak(minutes, people * CO2_PERSON) * 1e6,
                      peak(minutes, people * WATER_PERSON) / 1.2e-3),
               steady("plan", share), steady("full", MOST)]
    if not summer:
        heat = max((WALLS[road] + FRESH * (1 - WINTER_SAVING * RECOVERY)) * (inside - outside) - PERSON_HEAT * (people - 1), 0)
        wh, mph = DRIVE[road]
        options.append(dict(options[0], name="recovery", miles=miles(BATTERY, wh, electricity(heat, heater, outside), mph)))
    wh, mph = DRIVE[road]
    return dict(share=share, stop=stop, minutes=minutes, enough=enough, off=BATTERY / wh, options=options)
