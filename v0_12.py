"""v0.12: windscreen temperature, and the outside air a car really meets at speed. Rules: docs/v0.12-test.md. Python v0_12.py"""
import numpy as np
import pandas as pd
from cabin.current import FRESH, GLASS, WALLS, WINTER_SAVING
from cabin.instrumented import ROOT, TESTS, load

BOLT, LEAF = "Chevrolet Bolt 2020", "Nissan Leaf Plus 2019"
yes = lambda ok: "PASS" if ok else "FAIL"


def model_b(mph, inside=10.):
    out = max(3.79 * (mph * 1.609) ** .8, 10)
    return (.005 + 1 / out) / (1 / inside + .005 + 1 / out)


def own_air(values):
    """The car's own outside-air sensor. The Bolt's file stores temperatures below zero with 512 added."""
    return values.where(values < 256, values - 512)


def windows():
    rows = []
    for test, phase in (("62009051", 5), ("62009052", 0), ("62009053", 7), ("62009054", 0), ("62009059", 5), ("62009060", 0), ("62009061", 7), ("62009062", 0)):
        d = pd.read_csv(ROOT / "bolt" / f"{test} Test Data.txt", sep="\t", encoding="latin1", low_memory=False).drop(columns="Test_ID").apply(pd.to_numeric, errors="coerce")
        t = d["Time[s]_RawFacilities"]
        d = d[d["Exhaust_Bag"] == phase] if phase else d[t >= t.max() - (t.max() - t.min()) / 4]
        rows.append(dict(test=test, mph=d["Dyno_Spd[mph]"].abs().mean(), lab=d["Cell_Temp[C]"].mean(), own=own_air(d["Veh_ambient_air_temp_HVAC__C"]).mean(),
                         cabin=d[["Cabin_Driver_Headrest_Temp__C", "Cabin_Pass_Headrest_Temp__C"]].mean(axis=1).mean(), glass=d["HVAC_windshield_temp_HVAC__C"].mean()))
    return pd.DataFrame(rows)


def error(w, air, share):
    return w[air] + share * (w["cabin"] - w[air]) - w["glass"]


if __name__ == "__main__":
    w = windows()
    b = w["mph"].map(model_b)
    print("Scored as written, with the lab's air sensor")
    print(f"  W1 model A (20%): {(error(w, 'lab', .2).abs() <= 3).sum()} of 8 within 3 C, {yes((error(w, 'lab', .2).abs() <= 3).sum() >= 6)}; town errors "
          + ", ".join(f"{e:+.1f}" for e in error(w, "lab", .2)[w.mph < 20]) + "; fast " + ", ".join(f"{e:+.1f}" for e in error(w, "lab", .2)[w.mph > 20]))
    print(f"  W2 model B (speed): {(error(w, 'lab', b).abs() <= 3).sum()} of 8, {yes((error(w, 'lab', b).abs() <= 3).sum() >= 6)}")
    rms = lambda x, k: np.sqrt((error(x, "lab", x["mph"].map(lambda m: model_b(m, k))) ** 2).mean())
    k = min(np.arange(1, 100, .1), key=lambda k: rms(w[:4], k))
    print(f"  W3 fitted on the -7 C day ({k:.1f} W/m2 C), error on the -18 C day {rms(w[4:], k):.1f} C, {yes(rms(w[4:], k) <= 2)}")
    saving = FRESH * WINTER_SAVING * .5 / (WALLS["city"] + FRESH)
    print(f"  W4 half the air recirculated saves {saving:.0%}, MAHLE's Bolt 17%, {yes(abs(saving - .17) <= .05)} (before v0.11: {FRESH * .5 / 80:.0%})")

    print("\nAfter the results (exploratory): which outside temperature is right?")
    for car, column in ((BOLT, "Veh_ambient_air_temp_HVAC__C"), (LEAF, "amb_temp_sensor_HVAC__C")):
        folder, tests = TESTS[car]
        for name in ("mild", "no sun", "-7", "-18", "65 mph -7", "65 mph -18"):
            d = load(car, name)
            d["own"] = own_air(pd.to_numeric(pd.read_csv(ROOT / folder / f"{tests[name][0]} Test Data.txt", sep="\t", encoding="latin1", low_memory=False)[column], errors="coerce"))
            gap = (d["cell"] - d["own"]).where(d["own"].between(-40, 60))
            fast = f"{gap[d.mph > 60].median():+.1f}" if (d.mph > 60).any() else "none"
            print(f"  {car:<22}{name:<11} lab sensor minus car's sensor: below 30 mph {gap[d.mph < 30].median():+.1f} C, above 60 mph {fast} C")
    share = (w["glass"] - w["own"]) / (w["cabin"] - w["own"])
    print("  Windscreen position with the car's sensor:", ", ".join(f"{s:.0%}" for s in share), f"; mean {share.mean():.0%} (used: {GLASS:.0%})")
    print("  Errors at 16%:", ", ".join(f"{e:+.1f}" for e in error(w, "own", GLASS)), "C")

    print("\nHeat needed per degree, fully warm: with the lab's sensor, with the car's own")
    for car, name, phase in ((BOLT, "-7 b", 7), (BOLT, "-18 b", 7), (LEAF, "-18 b", 7), (BOLT, "-7 b", 5), (BOLT, "-18 b", 5), (LEAF, "-18 b", 5),
                             (BOLT, "65 mph -7", 1), (BOLT, "65 mph -18", 1), (LEAF, "65 mph -18", 1)):
        folder, tests = TESTS[car]
        d = load(car, name)
        column = "Veh_ambient_air_temp_HVAC__C" if folder == "bolt" else "amb_temp_sensor_HVAC__C"
        d["own"] = own_air(pd.to_numeric(pd.read_csv(ROOT / folder / f"{tests[name][0]} Test Data.txt", sep="\t", encoding="latin1", low_memory=False)[column], errors="coerce"))
        d = d[d["phase"] == phase]
        if "65" in name:
            d = d[d["t"] > d["t"].max() - 1800]
        m = d.mean()
        q = max(m["heater"], 0) + max(m["compressor"], 0)
        print(f"  {car:<22}{name:<11}{m['mph']:3.0f} mph: {q / (m['cabin'] - m['cell']):4.0f}  {q / (m['cabin'] - m['own']):4.0f} W per C")
