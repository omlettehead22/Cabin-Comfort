"""Fit the five models from docs/v0.2-test.md."""
import numpy as np
from scipy.optimize import least_squares
from cabin.i3 import DT
from cabin.multipart import NAMES, AIR, one_temperature, simulate_parts

START = dict(heater_ua=60., vent_ua=80., int_ua=50., int_c=60e3, cool_c=15e3,
             shell_ua=20., shell_c=50e3, out_ua=20., out_v=0.3, sun_a=0.3)
OFF = dict(heater_ua=60., vent_ua=0., int_ua=0., int_c=1., cool_c=1.,
           shell_ua=0., shell_c=1., out_ua=0., out_v=0., sun_a=0.)
FREE = {2: ["heater_ua", "vent_ua", "cool_c"]}
FREE[3] = FREE[2] + ["int_ua", "int_c"]
FREE[4] = FREE[3] + ["shell_ua", "shell_c", "out_ua", "out_v"]
FREE[5] = FREE[4] + ["sun_a"]
LABEL = {1: "One temperature", 2: "+ coolant loop", 3: "+ interior", 4: "+ shell/glass", 5: "+ estimated sun"}


def states(model, x, t):
    """All part temperatures for one trip (models 2-5)."""
    p = dict(OFF, **dict(zip(FREE[model], np.exp(x))))
    T0 = [t.coolant0, t.air[0], t.air[0], (t.air[0] + t.out[0]) / 2]
    return simulate_parts(T0, t.power, t.out, t.speed, t.sun, DT, [p[k] for k in NAMES])


def predict(model, x, t):
    if model == 1:
        return one_temperature(t.air[0], t.power, t.out, DT, *np.exp(x))
    return states(model, x, t)[:, AIR]


def fit(model, trips, x0=None):
    """Least squares with every trip counting equally, whatever its length."""
    if x0 is None:
        x0 = np.log([50e3, 100.]) if model == 1 else np.log([START[k] for k in FREE[model]])
    res = lambda x: np.concatenate([(predict(model, x, t) - t.air) / np.sqrt(len(t.air)) for t in trips])
    return least_squares(res, x0, x_scale=1.0, bounds=(x0 - 5, x0 + 5))


def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))
