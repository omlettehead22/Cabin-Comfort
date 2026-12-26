"""Why v0.2 failed. Uses TRAINING days only; exploratory, done after seeing the held-out result."""
import sys
import numpy as np
from scipy.optimize import least_squares
from cabin.fit import FREE, OFF, fit, predict, rmse
from cabin.i3 import DT, HELD_OUT, load_winter
from cabin.multipart import AIR, NAMES, simulate_parts

trips = load_winter(sys.argv[1] if len(sys.argv) > 1 else "data/i3")
train = [t for k, t in trips.items() if k not in HELD_OUT]
last = int(600 / DT)
KEYS = ["heater_ua", "cool_c", "int_ua", "int_c"]


def holding_loss(ts):
    """Heater power per degree above outside in the last 10 min of trips over 20 min (W/K)."""
    return float(np.median([t.power[-last:].mean() / (t.air[-last:] - t.out[-last:]).mean()
                            for t in ts if len(t.air) * DT > 1200]))


def run(x, loss, t):
    p = dict(OFF, vent_ua=loss, **dict(zip(KEYS, np.exp(x))))
    return simulate_parts([t.coolant0, t.air[0], t.air[0], t.out[0]], t.power, t.out, t.speed, t.sun,
                          DT, [p[k] for k in NAMES])[:, AIR]


def refit(ts):
    loss = holding_loss(ts)
    res = lambda x: np.concatenate([(run(x, loss, t) - t.air) / np.sqrt(len(t.air)) for t in ts])
    return least_squares(res, np.log([60, 15e3, 50, 60e3])).x, loss


x3 = fit(3, train).x
print(f"Loss the model learned: {np.exp(x3[FREE[3].index('vent_ua')]):.0f} W/K")
print(f"Loss seen when holding temperature: {holding_loss(train):.0f} W/K")
a, b = {}, {}
for day in sorted({t.day for t in train}):
    rest = [t for t in train if t.day != day]
    xa, (xb, loss) = fit(3, rest, x3).x, refit(rest)
    for t in train:
        if t.day == day:
            a[t.name], b[t.name] = rmse(predict(3, xa, t), t.air), rmse(run(xb, loss, t), t.air)
print("\nLeave-one-day-out RMSE, training days (median / mean / worst)")
for n, s in (("as tested", a), ("loss fixed from steady driving", b)):
    v = list(s.values())
    print(f"  {n:<32}{np.median(v):.2f} / {np.mean(v):.2f} / {max(v):.2f}")
print(f"  B28, the one training trip started right after another: {a['B28']:.2f} -> {b['B28']:.2f}")
x, loss = refit(train)
print("  refitted values:", {k: float(f"{np.exp(v):.3g}") for k, v in zip(KEYS, x)})
