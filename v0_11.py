"""v0.11: winter savings corrected to the two vehicles measured with recirculation on and off. Python v0_11.py
The measurements were read before this was written, so the last line is a sense check, not a blind test."""
from cabin.current import FRESH, LEAK, RHO_CP, WALLS, WINTER_SAVING, fresh_flow, run
from cabin.recirculation import Cabin, share_for_co2

TRUCK = dict(fresh=3311, recirculated=2470, insulated_fresh=2886, insulated_recirculated=2263, insulated_exchanger=2571)  # W, -7 C out, 23 C in
LEAF = (.25, .30)
most = 1 - LEAK / fresh_flow(0)
town = WALLS["city"] + FRESH
calculated = FRESH * most / town
truck = 1 - TRUCK["recirculated"] / TRUCK["fresh"]
target = (truck + sum(LEAF) / 2) / 2
print(f"Full recirculation saves: truck {truck:.1%}, Leaf {LEAF[0]:.0%}-{LEAF[1]:.0%}, our calculation {calculated:.1%}")
print(f"Correction: {target:.1%} / {calculated:.1%} = {target / calculated:.2f} (used: {WINTER_SAVING}); from either vehicle alone {truck/calculated:.2f} or "
      f"{LEAF[0]/calculated:.2f}-{LEAF[1]/calculated:.2f}")
unrecovered = RHO_CP * 100 / 3.6 * 30
recovery = 1 - (TRUCK["insulated_exchanger"] - TRUCK["insulated_recirculated"]) / unrecovered
print(f"Truck heat exchanger: 100 m3/h of fresh air cost {TRUCK['insulated_exchanger'] - TRUCK['insulated_recirculated']} W instead of {unrecovered:.0f}, so {recovery:.0%} recovered")
print("\nSaving at 0 C with CO2 at 1000 ppm, automatic switching")
for people in (1, 2, 3):
    q = share_for_co2(Cabin(), people)
    a, b = run(0, people=people), run(0, people=people, recirculated=q)
    print(f"  {people} people: {1 - b['power']/a['power']:.0%}, {a['miles']:.0f} to {b['miles']:.0f} miles")
q = share_for_co2(Cabin(), 1)
print("  driver alone if only the lowest or highest measured vehicle were right:",
      ", ".join(f"{FRESH * k / calculated * q / town:.0%}" for k in LEAF))
print("\nChecks not used to set the correction")
print(f"  Wei 2023, model checked on a car, 70% at 0 C: 25%; ours {FRESH * WINTER_SAVING * .7 / town:.0%}, before the correction {FRESH * .7 / town:.0%}")
print(f"  MAHLE heat recovery, supplier's claim: 20%; ours {FRESH * WINTER_SAVING * recovery / town:.0%}, before the correction {FRESH * recovery / town:.0%}")
