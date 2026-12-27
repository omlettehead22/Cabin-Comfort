# Heater types (v0.8.2)

| | Plain electric heater | Heat pump with electric backup |
|---|---|---|
| How it works | Like a kettle: 1 unit of electricity gives 1 unit of heat | Pulls heat in from outside, so it gives more heat than it uses |
| Heat per unit of electricity | 1 at any temperature | 2.4 at 0 C, 1.6 at -7 C, 1.4 at -10 C, 1.0 at -18 C (backup only) |
| Cars we tested | Ford Focus Electric 2013, Chevrolet Spark EV 2015, Mercedes B-Class Electric 2015 (assumed), Chevrolet Bolt 2020 | Nissan Leaf SV 2013, Kia Soul EV 2015, VW e-Golf 2015, BMW i3 2014, Nissan Leaf Plus 2019 |
| Measured at -7 C, about an hour in | 88-112 W of electricity per degree | 29-72 W per degree |
| Measured at -7 C, fully warm | 79 W (Bolt) | 48 W (Leaf Plus) |
| 0 C city range, fresh air | 75 miles | 96 miles (86 to 101) |
| 0 C city range, 72% recirculated | 82 miles | 100 miles (92 to 105) |

Range rows use the i3's battery and driving energy, a driver alone and 80 W of heat per degree (v0.9.2).

**Choose one:** the Heater switch in the [calculator](../calculator/index.html), or in code
`electricity(heat, "electric" or "heat pump", outside)` from `cabin/heaters.py`.

**Where the heat-pump numbers come from.** Humphries and Loiselle-Lapointe [1] tested two Tesla Model 3s, one of each kind.
They estimated 0.80-1.93 at -10 C, 1.09-2.10 at -7 C and 1.53-3.33 at 0 C. We use the middle of each range. At -18 C we
use 1.0: in v0.9 we saw the Leaf Plus switch its heat pump off there and heat with electricity alone. At -7 C the same car gave
about 1.7, close to our 1.6. Above 0 C we keep the 0 C value because we found no data.

**Does choosing the heater help? A little.** (`python v0_8_2.py`. We had already seen these cars, so this is not a blind test.)
- At -7 C, cars within 25% go from 2 to 3 of 7, and the typical error from 33% to 28%.
- The Leaf improves from 46% to 6% out. The e-Golf is still 64% out.
- Every plain-heater car still uses 16-33% **more** than we say. v0.9 found the likely reason: they were measured about an hour after a cold start and
  were still warming up.
- At -18 C only the i3 is close. The e-Golf and B-Class use about twice what we say, perhaps because they were still warming up.

[1] is in the [references](references.md).
