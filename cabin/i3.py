"""Read the TUM BMW i3 winter trips (doi:10.21227/6jr9-5235). Rules: docs/v0.2-test.md."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import openpyxl
import pandas as pd
from cabin.multipart import sun_estimate

DT = 5.0  # seconds
AIR_SENSORS = [f"Temperature {p} {w} [°C]" for p in ("Head", "Footweel") for w in ("Driver", "Co-Driver")]
EXCLUDED = {"B02", "B38"}
CUT_MINUTES = {"B04": 15, "B09": 45, "B36": 37}
HELD_OUT = ["B05", "B06", "B09", "B15", "B16", "B17", "B21", "B22", "B30", "B31", "B37"]


@dataclass
class Trip:
    name: str
    day: str
    weather: str
    power: np.ndarray    # heater electrical power, W
    out: np.ndarray      # outside temperature, C
    speed: np.ndarray    # km/h
    sun: np.ndarray      # estimated, W/m2 (not measured)
    air: np.ndarray      # mean of four cabin air sensors, C
    coolant0: float      # coolant temperature at the start, C
    start: np.datetime64 = None
    whole: bool = True   # False if the end of the trip was cut


def load_winter(folder):
    folder = Path(folder)
    info = {}
    for r in openpyxl.load_workbook(folder / "Overview.xlsx", data_only=True).active.iter_rows(values_only=True):
        if r[0] and str(r[0]).startswith("TripB"):
            s = r[1].replace("_", "-")  # e.g. 2019-12-08-09-38-26
            info[r[0][4:]] = (s[:10], f"{s[:10]} {s[11:16].replace('-', ':')}", r[3],
                              np.datetime64(f"{s[:10]}T{s[11:].replace('-', ':')}"))
    trips = {}
    for name, (day, start, weather, stamp) in info.items():
        if name in EXCLUDED:
            continue
        d = pd.read_csv(folder / f"Trip{name}.csv", sep=";", encoding="latin1", low_memory=False)
        d["air"] = d[AIR_SENSORS].mean(axis=1, skipna=False)
        # Stop at the first long loss of the air sensors; bridge short ones.
        lost = d["air"].isna().astype(int).groupby(d["air"].notna().cumsum()).cumsum()
        end = d["Time [s]"].iloc[-1]
        if (lost >= 600).any():
            end = d["Time [s]"].iloc[int(np.argmax(lost >= 600)) - 600]
        end = min(end, 60 * CUT_MINUTES.get(name, 1e9))
        whole = end >= d["Time [s]"].iloc[-1]
        d = d[d["Time [s]"] <= end]
        g = d.groupby((d["Time [s]"] // DT).astype(int)).mean(numeric_only=True).interpolate(limit_direction="both")
        trips[name] = Trip(name, day, weather,
                           g["Heating Power LIN [W]"].values, g["Ambient Temperature [°C]"].values,
                           g["Velocity [km/h]"].values,
                           sun_estimate(start, weather, np.arange(len(g)) * DT),
                           g["air"].values, float(g["Coolant Temperature Heatercore [°C]"].iloc[0]), stamp, bool(whole))
    return trips
