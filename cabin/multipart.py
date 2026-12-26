"""Cabin split into parts: heater coolant, air, interior, shell/glass.

Heat flows (W) between neighbours are  UA * (temperature difference).

    heater power -> coolant -> air -> outside (ventilation and leaks)
                               air <-> interior (seats, dashboard) <- sunlight
                               air <-> shell and glass -> outside (faster car, more loss)
"""
import numpy as np
from numba import njit

COOLANT, AIR, INTERIOR, SHELL = range(4)
AIR_C = 3.6e3  # J/K, about 3 m3 of air. Assumed, not fitted.
NAMES = ["heater_ua", "vent_ua", "int_ua", "int_c", "cool_c",
         "shell_ua", "shell_c", "out_ua", "out_v", "sun_a"]


@njit(cache=True)
def _run(T0, power, out, speed, sun, dt, p):
    hu, vu, iu, ic, cc, su, sc, ou, ov, sa = p
    T = np.empty((len(power), 4))
    T[0] = T0
    # Implicit steps: stable even though air reacts much faster than seats.
    for k in range(1, len(power)):
        w, a, i, s = T[k - 1]
        P, To, uo, S = power[k], out[k], ou + ov * speed[k], sun[k]
        # Each neighbour's new temperature is  c + m * (new air temperature).
        dw = cc / dt + hu; cw = (cc / dt * w + P) / dw; mw = hu / dw
        di = ic / dt + iu; ci = (ic / dt * i + sa * S) / di; mi = iu / di
        ds = sc / dt + su + uo; cs = (sc / dt * s + uo * To) / ds; ms = su / ds
        top = AIR_C / dt * a + hu * cw + vu * To + iu * ci + su * cs
        bot = AIR_C / dt + hu * (1 - mw) + vu + iu * (1 - mi) + su * (1 - ms)
        a = top / bot
        T[k, 0] = cw + mw * a
        T[k, 1] = a
        T[k, 2] = ci + mi * a
        T[k, 3] = cs + ms * a
    return T


def simulate_parts(T0, power, out, speed, sun, dt, params):
    """Free run. Returns temperatures [time, part] in degC."""
    return _run(*(np.asarray(x, float) for x in (T0, power, out, speed, sun)), float(dt),
                np.asarray(params, float))


def one_temperature(t0, power, out, dt, c, ua):
    """v0.1's model with heater power added."""
    T = np.empty(len(power))
    T[0] = t0
    decay = np.exp(-dt * ua / c)
    for k in range(1, len(power)):
        target = out[k] + power[k] / ua
        T[k] = target + (T[k - 1] - target) * decay
    return T


# Rough share of clear-sky sun by TUM's weather note. A judgement, not a measurement.
CLOUD = {"sunny": 1.0, "slightly cloudy": 0.6, "sunrise": 0.6, "sunset": 0.6,
         "cloudy": 0.2, "dark": 0.0, "dark, little rainy": 0.0}


def sun_estimate(start, weather, seconds, lat=48.14, lon=11.58):
    """Estimated sun on flat ground in Munich, W/m2 (Haurwitz clear sky x cloud share)."""
    t0 = np.datetime64(start.replace(" ", "T"))
    day = int((t0.astype("datetime64[D]") - t0.astype("datetime64[Y]").astype("datetime64[D]")).astype(int)) + 1
    clock = (t0 - t0.astype("datetime64[D]")).astype("timedelta64[s]").astype(int) + np.asarray(seconds)
    b = 2 * np.pi * (day - 81) / 364
    eot = 9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)
    solar_h = clock / 3600 + (4 * (lon - 15) + eot) / 60  # winter time, UTC+1
    decl = np.radians(23.45) * np.sin(2 * np.pi * (284 + day) / 365)
    la = np.radians(lat)
    sinh = np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(np.radians(15 * (solar_h - 12)))
    s = np.maximum(sinh, 1e-6)
    return np.where(sinh > 0, 1098 * s * np.exp(-0.057 / s), 0.0) * CLOUD[weather]
