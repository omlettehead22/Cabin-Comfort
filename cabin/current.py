"""The current best model in one place (v0.9.2). The calculator is a copy of this; tests/test_v07.py checks they agree.
Older versions keep their own settings so their results can still be rerun."""
from cabin.comfort import comfort
from cabin.cooling import Summer, load
from cabin.heaters import electricity
from cabin.range import miles
from cabin.recirculation import Cabin, PERSON_HEAT, RHO_CP, saturation, settled

FRESH = 39.0                              # W per C carried out by fresh air with no recirculation (32 L/s). Not measured directly.
WALLS = {"city": 41.0, "open": 53.0}      # W per C: totals of 80 in town and 92 at 48 mph, measured on the Leaf Plus and Bolt
SUMMER_SAVING = 0.46                      # two real cars saved 0.48 and 0.44 of what the v0.5 model calculates
COOLING_PER_UNIT = 2.9
BATTERY = 18500.0                         # Wh, and driving energy, BMW i3 2014
DRIVE = {"city": (155.55576836979498, 19.516443233695348), "open": (185.4147735491256, 48.248421445404546)}
COLD_START = (14.0, 30.0)                 # extra Wh of heat per C to warm the car through once: lowest and highest of three cars


def run(outside, inside=22.0, summer=False, recirculated=0.0, people=1, road="city", heater="electric", rh=0.5, sun=0.0):
    fresh = FRESH / RHO_CP * (1 - recirculated)
    if summer:
        heat = load(Cabin(), Summer(outside, rh, sun), SUMMER_SAVING * recirculated, people, inside=inside)["total"]
        power, cabin_rh, clo = max(heat, 0) / COOLING_PER_UNIT, 0.5, 0.5
    else:
        heat = max((WALLS[road] + RHO_CP * fresh) * (inside - outside) - PERSON_HEAT * (people - 1), 0)
        air = settled(Cabin(), outside, recirculated, people, inside)
        power, cabin_rh, clo = electricity(heat, heater, outside), min(air["water"] / saturation(inside), 1), 1.0
    wh, mph = DRIVE[road]
    return dict(heat=heat, power=power, miles=miles(BATTERY, wh, power, mph), co2=settled(Cabin(), 0, recirculated, people)["co2"],
                pmv=comfort(inside, outside, cabin_rh, clo))


def cold_start_miles(outside, inside=22.0, road="city"):
    """Miles lost once per cold start with a plain electric heater: lowest and highest."""
    wh, mph = DRIVE[road]
    per_mile = wh + run(outside, inside, road=road)["power"] / mph
    return tuple(k * max(inside - outside, 0) / per_mile for k in COLD_START)
