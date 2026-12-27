"""Heater types: how much heat each gives per unit of electricity. Sources: docs/heaters.md."""
import numpy as np

HEATERS = {"electric": "Plain electric heater", "heat pump": "Heat pump with electric backup"}
# Heat per unit of electricity. -10, -7 and 0 C: low and high ends measured on two Tesla Model 3s (Humphries 2026),
# with the midpoint as our central value. -18 C: backup heater only, as Argonne saw on a Leaf. Above 0 C: held, no data.
OUTSIDE = (-18., -10., -7., 0.)
LOW, HIGH = (1.0, 0.80, 1.09, 1.53), (1.0, 1.93, 2.10, 3.33)
MID = tuple((a + b) / 2 for a, b in zip(LOW, HIGH))


def heat_per_unit(heater, outside, case="mid"):
    if heater == "electric":
        return 1.0
    if heater != "heat pump":
        raise ValueError(f"Unknown heater {heater!r}. Choose from {list(HEATERS)}")
    return float(np.interp(outside, OUTSIDE, dict(low=LOW, mid=MID, high=HIGH)[case]))


def electricity(heat, heater, outside, case="mid"):
    """Electrical power (W) needed to deliver this much heat (W)."""
    return heat / heat_per_unit(heater, outside, case)
