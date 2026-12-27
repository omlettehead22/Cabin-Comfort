"""The current best model in one place (v0.12). The calculator is a copy of this; tests/test_v07.py checks they agree.
Older versions keep their own settings so their results can still be rerun."""
from cabin.comfort import comfort
from cabin.cooling import Summer, load
from cabin.heaters import electricity
from cabin.range import miles
from cabin.recirculation import Cabin, PERSON_HEAT, RHO_CP, saturation, settled

FRESH = 39.0                              # W per C carried out by air at slider 0 (32 L/s): the cars' own setting in the tests, inferred
LEAK = 4.0                                # L/s that still gets in with everything recirculated (Fruin 2011, low end for an 8-year-old car)
RECIRC_MODE = (3.7, 11.8)                 # L/s, recirculation on, 8-year-old car, 3.3-4.7 m3 cabin (Fruin 2011)
FRESH_MODE = (41.0, 136.0)                # L/s, fresh-air mode (Hudda and Fruin 2018)
FAN_HIGH = (62.5, 83.3)                   # L/s, six parked cars, second-highest fan (Knibbs 2009)
CO2_ROOM = 1000                           # ppm
WALLS = {"city": 41.0, "open": 48.0}      # W per C: totals of 80 in town and 87 at 48 mph, measured on the Leaf Plus and Bolt
GLASS = 0.16                              # windscreen sits 16% of the way from outside to cabin temperature (Bolt sensor, 14-20%, 16-65 mph)
WINTER_SAVING = 0.62                      # full recirculation saved 25% (truck, Dvorak 2025) and 25-30% (Leaf, Russi 2022); we calculate 43%
SUMMER_SAVING = 0.46                      # two real cars saved 0.48 and 0.44 of what the v0.5 model calculates
COOLING_PER_UNIT = 2.9
BATTERY = 18500.0                         # Wh, and driving energy, BMW i3 2014
DRIVE = {"city": (155.55576836979498, 19.516443233695348), "open": (185.4147735491256, 48.248421445404546)}
COLD_START = (14.0, 30.0)                 # extra Wh of heat per C to warm the car through once: lowest and highest of three cars


def fresh_flow(recirculated):
    """Fresh air, L/s. A car is never sealed, so it cannot fall below the leakage."""
    return max(FRESH / RHO_CP * (1 - recirculated), LEAK)


def run(outside, inside=22.0, summer=False, recirculated=0.0, people=1, road="city", heater="electric", rh=0.5, sun=0.0):
    recirculated = min(recirculated, 1 - LEAK * RHO_CP / FRESH)
    if summer:
        heat = load(Cabin(), Summer(outside, rh, sun), SUMMER_SAVING * recirculated, people, inside=inside)["total"]
        power, cabin_rh, clo = max(heat, 0) / COOLING_PER_UNIT, 0.5, 0.5
    else:
        heat = max((WALLS[road] + FRESH * (1 - WINTER_SAVING * recirculated)) * (inside - outside) - PERSON_HEAT * (people - 1), 0)
        air = settled(Cabin(), outside, recirculated, people, inside)
        power, cabin_rh, clo = electricity(heat, heater, outside), min(air["water"] / saturation(inside), 1), 1.0
    wh, mph = DRIVE[road]
    return dict(heat=heat, power=power, miles=miles(BATTERY, wh, power, mph), co2=settled(Cabin(), 0, recirculated, people)["co2"],
                pmv=comfort(inside, outside, cabin_rh, clo, glass=GLASS))


def cold_start_miles(outside, inside=22.0, road="city"):
    """Miles lost once per cold start with a plain electric heater: lowest and highest."""
    wh, mph = DRIVE[road]
    per_mile = wh + run(outside, inside, road=road)["power"] / mph
    return tuple(k * max(inside - outside, 0) / per_mile for k in COLD_START)
