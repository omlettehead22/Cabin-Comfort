"""Exploratory, done after seeing v0.8's results: a second, independent route to climate power.
Extra battery energy over the whole last part of the city cycle, cold minus climate-off, divided by time.
It also includes extra tyre, drivetrain and battery losses in the cold, so it should come out higher."""
import numpy as np
import pandas as pd
from cabin.cars import CARS, ROOT, SETPOINT, climate


def mean_power(folder, test, phase):
    d = pd.read_csv(ROOT / folder / f"{test} Test Data.txt", sep="\t", encoding="latin1")
    d = d[d["Phase_#"] == phase]
    return (d["HV_Battery_Voltage[V]"] * d["HV_Battery_Current[A]"]).mean()


for name, (folder, kind, tests) in CARS.items():
    off = np.mean([mean_power(folder, *t) for t in tests["off"]])
    for c in ("cold", "very cold", "hot"):
        if c in tests:
            on = np.mean([mean_power(folder, *t) for t in tests[c]])
            r = climate(name, c)
            print(f"{name:<32}{kind:<17}{c:<10} whole cycle {on-off:6.0f} W   standstill {r['power']:6.0f} W   stops {r['n']}")

# Is the cooling pass real skill, or would one number for every car do as well?
from cabin.cooling import Summer, load
from cabin.recirculation import Cabin
hot = {n: climate(n, "hot") for n in CARS}
measured = np.array([r["power"] for r in hot.values()])
model = np.array([load(Cabin(), Summer(r["temp"], r["rh"], 850), 0)["total"] / 2.9 for r in hot.values()])
others = np.array([np.mean(np.delete(measured, i)) for i in range(len(measured))])
print(f"\ncooling, 7 cars: model median error {100*np.median(abs(model/measured-1)):.0f}%, "
      f"average of the other cars {100*np.median(abs(others/measured-1)):.0f}%, "
      f"correlation of model with measurement {np.corrcoef(model, measured)[0,1]:.2f}")
