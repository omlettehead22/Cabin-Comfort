"""v0.3: air + interior, where the interior also loses heat outside and starts at a
temperature worked out from the car's recent history. Rules: docs/v0.3-test.md."""
import numpy as np
from scipy.optimize import least_squares
from cabin.i3 import DT
from cabin.multipart import NAMES, simulate_parts

KEYS = ["heater_ua", "vent_ua", "cool_c", "int_ua", "int_c", "int_out_ua"]
START = np.log([60., 40., 15e3, 100., 100e3, 30.])
MAX_PARKED = 180 * 60  # seconds
HOT_COOLANT = 40.0     # C
AIR, INTERIOR = 1, 3   # columns returned by simulate()


def _params(x):
    v = dict(zip(KEYS, np.exp(x)))
    # The solver's fourth part already loses heat outside, so the interior uses that slot.
    p = dict(heater_ua=v["heater_ua"], vent_ua=v["vent_ua"], int_ua=0., int_c=1., cool_c=v["cool_c"],
             shell_ua=v["int_ua"], shell_c=v["int_c"], out_ua=v["int_out_ua"], out_v=0., sun_a=0.)
    return [p[k] for k in NAMES]


def simulate(x, t, interior0):
    T0 = [t.coolant0, t.air[0], t.air[0], interior0]
    return simulate_parts(T0, t.power, t.out, t.speed, t.sun, DT, _params(x))


def steady_interior(x, air, out):
    ua, loss = np.exp(x[KEYS.index("int_ua")]), np.exp(x[KEYS.index("int_out_ua")])
    return (ua * air + loss * out) / (ua + loss)


def _parked(prev, t):
    end = prev.start + np.timedelta64(int(len(prev.air) * DT), "s")
    return max(0.0, (t.start - end) / np.timedelta64(1, "s"))


def sources(trips):
    """Which starting rule each trip uses: {name: (rule, previous trip or None)}."""
    out, prev = {}, None
    for t in sorted(trips, key=lambda t: t.start):
        if prev is not None and prev.whole and _parked(prev, t) <= MAX_PARKED:
            out[t.name] = ("previous", prev.name)
        elif t.coolant0 >= HOT_COOLANT:
            out[t.name] = ("steady", None)
        else:
            out[t.name] = ("air", None)
        prev = t
    return out


def start_interior(x, name, trips, src):
    t = trips[name]
    rule, before = src[name]
    if rule == "air":
        return t.air[0]
    if rule == "steady":
        return steady_interior(x, t.air[0], t.out[0])
    prev = trips[before]
    T = simulate(x, prev, start_interior(x, before, trips, src))[-1]
    n = int(_parked(prev, t) / DT) + 1
    if n > 1:  # heater off, standing still
        z = np.zeros(n)
        T = simulate_parts(T, z, np.linspace(prev.out[-1], t.out[0], n), z, z, DT, _params(x))[-1]
    return T[INTERIOR]


def predict(x, name, trips, src, old_start=False):
    t = trips[name]
    return simulate(x, t, t.air[0] if old_start else start_interior(x, name, trips, src))[:, AIR]


def fit(names, trips, src, old_start=False, x0=START):
    res = lambda x: np.concatenate([(predict(x, n, trips, src, old_start) - trips[n].air)
                                    / np.sqrt(len(trips[n].air)) for n in names])
    return least_squares(res, x0, bounds=(START - 5, START + 5)).x
