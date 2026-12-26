"""v0.2: fit on training days, score on held-out days. See docs/v0.2-test.md."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cabin.fit import FREE, LABEL, fit, predict, rmse
from cabin.i3 import DT, HELD_OUT, load_winter

trips = load_winter(sys.argv[1] if len(sys.argv) > 1 else "data/i3")
train = [t for k, t in trips.items() if k not in HELD_OUT]
test = [trips[k] for k in HELD_OUT]
warm = int(600 / DT)

print(f"{len(train)} training trips, {len(test)} held-out trips\n")
print(f"{'model':<18}{'train':>7}{'unseen':>8}{'worst':>7}{'first 10 min':>14}{'after':>7}")
X, score = {}, {}
for m in range(1, 6):
    X[m] = fit(m, train).x
    err = [predict(m, X[m], t) - t.air for t in test]
    score[m] = [rmse(e, 0) for e in err]
    print(f"{LABEL[m]:<18}{np.median([rmse(predict(m, X[m], t), t.air) for t in train]):7.2f}"
          f"{np.median(score[m]):8.2f}{max(score[m]):7.2f}"
          f"{np.median([rmse(e[:warm], 0) for e in err]):14.2f}"
          f"{np.median([rmse(e[warm:], 0) for e in err]):7.2f}")
print(f"{'Always 22 C':<18}{'':>7}{np.median([rmse(22, t.air) for t in test]):8.2f}")

s4, s1 = np.median(score[4]), np.median(score[1])
print(f"\nPass mark A (model 4 at 1.5 C or less): {s4:.2f} C -> {'PASS' if s4 <= 1.5 else 'FAIL'}")
print(f"Pass mark B (20% better than model 1):  {100*(1-s4/s1):.0f}% -> {'PASS' if s4 <= 0.8*s1 else 'FAIL'}")

print("\nPer held-out trip (RMSE, C):  one temperature / + interior / + shell")
for i, t in enumerate(test):
    print(f"  {t.name}  {t.weather:<16}{score[1][i]:6.2f}{score[3][i]:6.2f}{score[4][i]:6.2f}"
          f"   mean error of '+ interior' {np.mean(predict(3, X[3], t) - t.air):+.2f}")
print("\nFitted values, '+ interior':", {k: float(f"{np.exp(v):.3g}") for k, v in zip(FREE[3], X[3])})

fig, axes = plt.subplots(3, 4, figsize=(14, 9), sharey=True)
for ax, t in zip(axes.ravel(), test):
    h = np.arange(len(t.air)) * DT / 60
    ax.plot(h, t.air, color="black", lw=1.6, label="measured cabin air")
    ax.plot(h, predict(1, X[1], t), color="#c26a00", ls=":", lw=1.8, label="one temperature")
    ax.plot(h, predict(3, X[3], t), color="#0072b2", lw=1.6, label="air + interior")
    ax.plot(h, t.out, color="grey", lw=0.8, label="outside")
    ax.set_title(f"{t.name}, {t.day}, {t.weather}", fontsize=9)
    ax.set_xlabel("minutes")
for ax in axes[:, 0]:
    ax.set_ylabel("degC")
axes[-1, -1].axis("off")
axes[-1, -1].legend(*axes[0, 0].get_legend_handles_labels(), loc="center", frameon=False)
fig.suptitle("Trips the model never saw during fitting (BMW i3, winter 2019/20)")
fig.tight_layout()
fig.savefig("figures/v0.2.png", dpi=100)
