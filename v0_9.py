"""v0.9: the pre-set checks on two cars with cabin thermometers. Rules: docs/v0.9-test.md."""
import numpy as np
from cabin.cooling import Summer, load as cooling
from cabin.heaters import electricity
from cabin.instrumented import TESTS, load, settled, simulate
from cabin.recirculation import Cabin

yes = lambda ok: "PASS" if ok else "FAIL"
KIND = {"Nissan Leaf Plus 2019": "heat pump", "Chevrolet Bolt 2020": "electric"}
DROPPED = {("Chevrolet Bolt 2020", "sun")}  # recorder failed for most of the settled part
rows = {(c, k): settled(c, k) for c in TESTS for k in ("-7", "-18", "sun", "no sun", "-7 b", "-18 b")}
scored = [(c, k) for c in TESTS for k in ("-7", "-18", "sun", "no sun") if (c, k) not in DROPPED]

print("J1: settled cabin air against the 22.2 C setting")
print(f"{'car':<24}{'test':<8}{'cell C':>7}{'cabin C':>9}{'vent C':>8}{'heater W':>10}{'compressor W':>14}{'good data':>11}")
for (c, k), r in rows.items():
    print(f"{c:<24}{k:<8}{r['cell']:7.1f}{r['cabin']:9.1f}{r['vent']:8.1f}{r['heater']:10.0f}{r['compressor']:14.0f}{100*r['good']:10.0f}%")
ok = [abs(rows[x]["cabin"] - 22.2) <= 2 for x in scored]
print(f"  within 2 C: {sum(ok)} of {len(ok)} -> J1 {yes(sum(ok) >= .75 * len(ok))}   (dropped: Bolt with sun)")

print("\nJ2: heating electricity, 75 W of heat per C, measured cabin temperature")
ok = []
for (c, k), r in rows.items():
    if k[0] == "-":
        w = electricity(75 * (r["cabin"] - r["cell"]), KIND[c], r["cell"])
        e = w / r["climate"] - 1
        if (c, k) in scored:
            ok.append(abs(e) <= .25)
        print(f"  {c:<24}{k:<8} predicted {w:5.0f}  measured {r['climate']:5.0f}  {100*e:+4.0f}%")
print(f"  within 25%: {sum(ok)} of {len(ok)} -> J2 {yes(sum(ok) >= .75 * len(ok))}")

print("\nJ3: cooling electricity, v0.5 model, measured cabin temperature")
ok, base = [], {}
for (c, k), r in rows.items():
    if "sun" in k:
        w = cooling(Cabin(), Summer(r["cell"], r["rh"], 0 if k == "no sun" else 850), 0, inside=r["cabin"])["total"] / 2.9
        e = w / r["climate"] - 1
        if (c, k) in scored:
            ok.append(abs(e) <= .30)
        print(f"  {c:<24}{k:<8} predicted {w:5.0f}  measured {r['climate']:5.0f}  {100*e:+4.0f}%{'' if (c,k) in scored else '   (not scored)'}")
print(f"  within 30%: {sum(ok)} of {len(ok)} -> J3 {yes(sum(ok) >= .75 * len(ok))}")

print("\nJ4: sun opening from lamps on minus lamps off")
c = "Nissan Leaf Plus 2019"
a, b = rows[c, "sun"], rows[c, "no sun"]
other = [cooling(Cabin(), Summer(r["cell"], r["rh"], 0), 0, inside=r["cabin"])["total"] for r in (a, b)]
area = ((a["climate"] - b["climate"]) * 2.9 - (other[0] - other[1])) / 850
print(f"  Leaf Plus: {area:.2f} m2 -> J4 {yes(.7 <= area <= 1.5)}")

print("\nJ5: cabin temperature from measured heat, cold start, first city cycle")
ok = []
for c, k in (("Chevrolet Bolt 2020", "-7"), ("Chevrolet Bolt 2020", "-18"), ("Nissan Leaf Plus 2019", "-7"), ("Nissan Leaf Plus 2019", "-18")):
    d = load(c, k)
    d = d[(d["t"] >= 0) & (d["t"] <= 1374)]
    if d["compressor"].clip(lower=0).mean() > 50:
        print(f"  {c:<24}{k:<5} skipped: heat pump running ({d['compressor'].mean():.0f} W), so heat delivered is not known")
        continue
    e = simulate(Cabin(), d, d["heater"]) - d["cabin"].to_numpy()
    rmse = np.sqrt(np.mean(e**2))
    ok.append((c, rmse <= 3))
    print(f"  {c:<24}{k:<5} start {d['cabin'].iloc[0]:5.1f} C, end {d['cabin'].iloc[-1]:5.1f} C, RMSE {rmse:4.1f} C, end error {e[-1]:+.1f} C")
print(f"  J5 {yes(all(x for _, x in ok) and len({c for c, _ in ok}) == 2)}")
