"""v0.9.3: recirculation with measured airflow. Published numbers were read before this was written, so it is not a blind test."""
from cabin.current import CO2_ROOM, FAN_HIGH, FRESH_MODE, LEAK, RECIRC_MODE, WALLS, fresh_flow, run
from cabin.recirculation import CO2_OUTSIDE, CO2_PERSON, RHO_CP

ls = lambda per_hour, m3: per_hour * m3 * 1000 / 3600
print("Fresh air entering real cars, litres a second (cabins of 3.3 to 4.7 m3)")
print(f"  fresh-air mode, 45-104 changes an hour:   {ls(45, 3.3):.0f}-{ls(104, 4.7):.0f}   (Hudda and Fruin 2018)")
print(f"  second-highest fan, parked, 225-300 m3/h: {225/3.6:.0f}-{300/3.6:.0f}, moving 271-399: {271/3.6:.0f}-{399/3.6:.0f}   (Knibbs 2009)")
print(f"  recirculation mode, 3-23 changes an hour: {ls(3, 3.3):.0f}-{ls(23, 4.7):.0f}   (Hudda and Fruin 2018)")
print(f"  recirculation mode, 8-year-old car, 4-9:  {ls(4, 3.3):.0f}-{ls(9, 4.7):.0f}   (Fruin 2011)")
print(f"  our model, slider at 0: {fresh_flow(0):.0f}; slider at 72%: {fresh_flow(.723):.0f}; never below {LEAK:.0f}")
need = CO2_PERSON / (CO2_ROOM - CO2_OUTSIDE) * 1e6
print(f"  needed per person for {CO2_ROOM} ppm: {need:.0f}")

co2 = lambda people, flow: CO2_OUTSIDE + people * CO2_PERSON / flow * 1e6
print("\nCO2 with two people, against a measured car (Jung 2017)")
lo, hi = (ls(a, v) for a, v in ((4, 3.3), (9, 4.7)))
print(f"  100% recirculation: measured about 3000 ppm, ours {co2(2, hi):.0f}-{co2(2, lo):.0f} for the leakage of an 8-year-old car")
print(f"  75% recirculation:  measured about 1000 ppm, ours {co2(2, FAN_HIGH[1]*.25 + hi):.0f}-{co2(2, FAN_HIGH[0]*.25 + lo):.0f} at Knibbs's parked fan flows")

print("\nHeat needed in town per degree, by air setting (W per C)")
w = WALLS["city"]
for name, a, b in (("full fresh air, high fan", *FAN_HIGH), ("as the test cars ran, measured total 80", 32.3, 32.3),
                   ("CO2 held at 1000 ppm, driver alone", need, need), ("recirculation button on", *RECIRC_MODE)):
    print(f"  {name:<42}{w + RHO_CP*a:4.0f}" + (f"-{w + RHO_CP*b:.0f}" if b != a else ""))
print("\nSaving at the CO2 limit, driver alone, if walls lose 30, 41 or 50 of the measured 80 W per C:",
      ", ".join(f"{100*(80 - k - RHO_CP*need)/80:.0f}%" for k in (30, 41, 50)))
full = [w + RHO_CP * f for f in FAN_HIGH]
print(f"Saving against full fresh air on a high fan: {100*(1-(w+RHO_CP*need)/full[0]):.0f}-{100*(1-(w+RHO_CP*need)/full[1]):.0f}%")
print(f"Heat recovery that saves 20% (MAHLE's claim) would need to recover {100*.2*80/39:.0f}% of the heat leaving with the air in our model")
