"""Cabin warm-up with three heat stores: air, interior (seats, trim, shell) and the heater's own coolant or casing.
Fitted after v0.9's results were seen; see docs/v0.9-explained.md."""
import numpy as np
from scipy.optimize import least_squares

LOSS = 80.0      # W per C, both v0.9 cars once fully warm in town. Fixed, not fitted.
AIR = 3600.0     # J per C
START, LOW, HIGH = (150., 60., 20., 150.), (20., 5., 1., 10.), (2000., 1000., 100., 2000.)


def cabin_air(p, t, outside, heat, start):
    """p: interior store (kJ/C), air-interior link (W/C), heater store (kJ/C), heater-air link (W/C)."""
    C, ua, Cw, hw = p
    dt, n = float(np.median(np.diff(t))), len(t)
    inverse = np.linalg.inv(np.array([[AIR / dt + LOSS + ua + hw, -ua, -hw], [-ua, C * 1e3 / dt + ua, 0],
                                      [-hw, 0, Cw * 1e3 / dt + hw]]))
    x = np.full(3, float(start))
    air = np.empty(n)
    air[0] = start
    for k in range(1, n):
        x = inverse @ np.array([AIR / dt * x[0] + LOSS * outside[k], C * 1e3 / dt * x[1], Cw * 1e3 / dt * x[2] + heat[k]])
        air[k] = x[0]
    return air


def fit(t, outside, heat, cabin):
    return least_squares(lambda p: cabin_air(p, t, outside, heat, cabin[0]) - cabin, START, bounds=(LOW, HIGH), x_scale=START).x


def typical_error(p, t, outside, heat, cabin):
    return float(np.sqrt(np.mean((cabin_air(p, t, outside, heat, cabin[0]) - cabin) ** 2)))
