"""One-temperature cabin model: dT/dt = (T_out + rise - T) / tau.

tau  : time constant in seconds (heat capacity / heat loss coefficient)
rise : how far above outside the cabin would settle, from sunlight (degC)
"""
import numpy as np
from scipy.optimize import least_squares


def simulate(t0, t_out, dt, tau, rise=0.0):
    """Free-running prediction. Only the first temperature is taken from data."""
    decay = np.exp(-dt / tau)
    T = np.empty(len(t_out))
    T[0] = t0
    for k in range(1, len(t_out)):
        target = t_out[k - 1] + rise
        T[k] = target + (T[k - 1] - target) * decay
    return T


def fit_tau(t_in, t_out, dt):
    """Time constant for a car with no sun on it (rise = 0)."""
    t_in, t_out = np.asarray(t_in), np.asarray(t_out)
    res = lambda p: simulate(t_in[0], t_out, dt, np.exp(p[0])) - t_in
    return float(np.exp(least_squares(res, [np.log(3000)]).x[0]))


def fit_exponential(t_in, dt):
    """(tau, final temperature) for a steady approach; ignores the outside sensor."""
    t_in = np.asarray(t_in)
    t = np.arange(len(t_in)) * dt
    res = lambda p: p[1] + (t_in[0] - p[1]) * np.exp(-t / np.exp(p[0])) - t_in
    x = least_squares(res, [np.log(600), t_in[-1]]).x
    return float(np.exp(x[0])), float(x[1])
