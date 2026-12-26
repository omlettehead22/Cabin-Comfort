"""v0.1: how well does one temperature describe a parked car?"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares
from cabin.data import load
from cabin.model import simulate, fit_tau, fit_exponential

runs = load(sys.argv[1] if len(sys.argv) > 1 else "data/Thermal Cabin Database.xlsx")
rmse = lambda a, b: float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))

# Run d: parked, closed, 5 hours, 1302 samples.
d = runs[("d", "winter")]
DT_D = 5 * 3600 / 1301
T, out = d["median"].values, d["outside"].values

# Fit on samples 300-800, predict 800 to the end without seeing it.
START, SPLIT = 300, 800
tau = fit_tau(T[START:SPLIT], out[START:SPLIT], DT_D)
pred = simulate(T[START], out[START:], DT_D, tau)
cut = SPLIT - START
print(f"Cool-down: fitted tau = {tau/60:.0f} min")
print(f"  RMSE on fitted part        {rmse(pred[:cut], T[START:SPLIT]):.2f} C")
print(f"  RMSE on unseen part        {rmse(pred[cut:], T[SPLIT:]):.2f} C")
print(f"  baseline 'cabin = outside' {rmse(out[SPLIT:], T[SPLIT:]):.2f} C")
print(f"  baseline 'no change'       {rmse(T[SPLIT], T[SPLIT:]):.2f} C")

print("\nDoes tau stay the same if the window moves?")
for a, b in [(150, 800), (200, 800), (300, 800), (400, 800), (500, 800), (800, 1302)]:
    print(f"  samples {a:>4}-{b:<4}  tau = {fit_tau(T[a:b], out[a:b], DT_D)/60:5.0f} min")

print("\nSame run, each sensor separately (samples 300 on):")
for col in ["windshield", "lsw", "rsw", "console", "rear"]:
    print(f"  {col:<10} tau = {fit_tau(d[col][300:], out[300:], DT_D)/60:5.0f} min")

# Run c: closed, engine off, in the sun after an air-conditioned drive.
# Sample IDs 235-302 cover 15 minutes (from the sheet's note).
c = runs[("c", "spring")]["median"].values[234:]
DT_C = 15 * 60 / (len(c) - 1)
tau_w, end = fit_exponential(c, DT_C)
t = np.arange(len(c)) * DT_C
print(f"\nWarm-up in sun: free fit says tau = {tau_w/60:.0f} min, heading to {end:.0f} C")
print("That end point is not physical. Fixing it instead:")
curves = {}
for fixed in (45.0, 55.0, 70.0):
    res = lambda p: fixed + (c[0] - fixed) * np.exp(-t / p[0]) - c
    tf = least_squares(res, [1000.0]).x[0]
    curves[fixed] = c + res([tf])
    print(f"  end {fixed:.0f} C -> tau = {tf/60:5.1f} min, RMSE {rmse(curves[fixed], c):.2f} C")

fig, ax = plt.subplots(2, 1, figsize=(9, 7))
h = np.arange(len(T)) * DT_D / 3600
ax[0].plot(h, T, label="cabin (median of 5 sensors)")
ax[0].plot(h, out, label="outside sensor", alpha=0.6)
ax[0].plot(h[START:], pred, "--", label=f"model, tau = {tau/60:.0f} min")
ax[0].axvline(h[SPLIT], color="grey", lw=1)
ax[0].text(h[SPLIT] + 0.05, ax[0].get_ylim()[1] - 4, "not used for fitting")
ax[0].set(xlabel="hours", ylabel="degC", title="Parked cool-down (run d, 27 Feb 2024)")
ax[0].legend()
m = np.arange(len(c)) * DT_C / 60
ax[1].plot(m, c, label="cabin (median)")
for fixed, y in curves.items():
    ax[1].plot(m, y, "--", label=f"exponential forced to end at {fixed:.0f} degC")
ax[1].set(xlabel="minutes", ylabel="degC", title="Warm-up in sun (run c, 17 May 2024)")
ax[1].legend()
fig.tight_layout()
fig.savefig("figures/v0.1.png", dpi=110)
