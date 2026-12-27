# Results by version

Every check, passed or failed, newest first. The short version is in the [README](../README.md).

## v0.12: windscreen temperature (failed three of four)
| Check | Result |
|---|---|
| 20% guess within 3 C on 6 of 8 runs | 4 of 8, **fail** |
| Formula with speed | 5 of 8, **fail** |
| Fitted on one day, used on another | 2.4 C, **fail** |
| 50% recirculation against MAHLE's Bolt | 15% against 17%, **pass** |

The failures came from the lab's air sensor reading 3-6 C warm at speed. [Details](v0.12-explained.md).

## v0.11: recirculation against two measured vehicles
| Check | Result |
|---|---|
| Heating saved with all air recirculated | calculated 43%, measured 25% (truck) and 25-30% (Leaf): **too high** |
| After scaling by 0.62, Wei 2023 at 70% | 21% against 25% (34% before) |
| After scaling by 0.62, MAHLE heat recovery | 21% against 20% (34% before) |

Published numbers were read first, so none of this is a blind test. [Details](v0.11-explained.md).

## v0.10: recirculation planner
| Check | Result |
|---|---|
| Recommendation keeps CO2 and fogging limits, and is the most allowed, 500 settings | pass |
| Button timing replayed second by second | peaks within 1%, pass |
| Page equals Python, 500 settings | pass |
| Against a real car | **not done** |

These test the code, not the physics. [Details](v0.10-explained.md).

## v0.9.2: open issues (failed all three checks)
| Check | Result |
|---|---|
| Warm-up stores from one car used on another | 42% typical error, **fail** |
| Heat loss at 48 mph used at 65 mph | 7-20% low, **fail** |
| Two cars agree on the sun | 2.05 and 0.11 m2, **fail** |

What was fixed, corrected and left open: [v0.9.2 test](v0.9.2-test.md).

## v0.9: two cars with a cabin thermometer (failed all five checks)
![v0.9](../figures/v0.9.png)

| Check | Result |
|---|---|
| Cabin within 2 C of the setting | 4 of 7, **fail** |
| Heating power within 25% | 2 of 4, **fail** (later the same day, not scored: 4 of 4) |
| Cooling power within 30% | 2 of 3, **fail** |
| Sun opening 0.7-1.5 m2 | 2.1, **fail** |
| Cabin temperature on a cold start within 3 C | 13-22 C, **fail** (v0.9.1, same car in other weather: about 2 C) |

[In plain words](v0.9-explained.md), [test](v0.9-test.md).

## v0.8.1 to v0.8.3: fixes, heater choice and published savings
| Update | What changed |
|---|---|
| v0.8.1 | Winter heating now counts the warmth of extra passengers (75 W each), as summer already did. Withdrew "savings are probably too high" for winter: it rested on one car. Noted that the plain-heater cars may also have been heating their batteries |
| v0.8.2 | [Heater types](heaters.md): choose plain electric or heat pump, in the model and the calculator |
| v0.8.3 | [Savings compared with six published studies](v0.8.3-explained.md): winter in the middle, summer about twice two real cars |

## v0.8: six more cars (failed two of three checks)
![v0.8](../figures/v0.8.png)

| Check | Result |
|---|---|
| The i3's 75 W per C within 25% for four of six new cars | one of six, **fail** |
| Predict an unseen car within 20% | median 47%, worst 160%, **fail** |
| Cooling power within 30% for four of six | six of six, **pass** |

At -7 C: heat-pump cars 29-60 W of electricity per degree, plain electric heaters 89-112 W.
[In plain words](v0.8-explained.md), [test](v0.8-test.md).

## v0.7: calculator
The same models in a web page. It matches the Python code on 600 random settings and reproduces the README range table.
[Checks](v0.7-test.md).

## v0.6: driving range and comfort
![v0.6](../figures/v0.6.png)

| Settled, driver alone | Climate power | City range | Highway range |
|---|---|---|---|
| Climate off | 0 W | 119 miles | 100 miles |
| 0 C, fresh air | 1650 W | 77 | 84 |
| 0 C, 72% recirculated | 1030 W | 89 | 89 |
| 35 C and sunny, fresh air | 911 W | 91 | 91 |
| 35 C and sunny, 72% recirculated | 607 W | 99 | 93 |

Climate costs more range in town because the car spends longer on each mile. At 0 C, each degree on the thermostat
costs about 1.3 city miles. Recirculating barely changes comfort (PMV -0.60 to -0.56 at 22 C).

| Pass mark ([set beforehand](v0.6-test.md)) | Result |
|---|---|
| F1: heater energy per real trip, median error 20% or less | 16%, **pass** |
| F2: total over 23 cold trips within 10% | 12% too low, **fail** |
| F3: city energy per mile within 15% of Argonne at three cold temperatures | -5%, -16%, -25%, **fail** |
| F4: comfort formula matches the ISO 7730 table | **pass** |

*(Added in v0.8: the lab car very probably has a heat pump, so a plain-heater car would likely miss by more.)*

**So real winter range is worse than shown**, increasingly so below about -5 C. In Argonne's city cycle, climate explains
about all of the extra energy at +2 C, 84% at -7 C and 74% at -18 C; the rest is likely cold tyres, battery and denser air.
PMV was designed for steady rooms, so comfort here is an estimate. No passengers were asked.

## v0.5: summer cooling
![v0.5](../figures/v0.5.png)

**Check against a real car.** In Argonne's hot lab (33 C while stopped, 850 W/m2 of sun lamps) the i3 used 651 W
for climate. The model, with nothing fitted to summer data, said 827 W (342-1710).
[The test was committed before the result](v0.5-test.md).

| Pass mark | Result |
|---|---|
| E1: measured value inside the predicted range | **pass**, though the range is wide |
| E2: within 30% of the central prediction | **pass**, measured is 21% lower |
| E3: at 40 C, sun, fresh air and walls each 20-47% of the load | **fail**: 26%, 52%, 20% |

E3 compares with a published cabin model that gets about a third each. Ours leans more on fresh air, so **the
recirculation savings below may be too high.**

| Weather | Saving, driver alone | Two people | Range, driver alone |
|---|---|---|---|
| Mild, 26 C, 50% humidity | 21% | 12% | 0-43% |
| Humid, 32 C, 75% | 45% | 27% | 0-68% |
| Hot, 35 C, 45% | 33% | 20% | 0-58% |
| Hot and dry, 42 C, 20% | 26% | 16% | 0-51% |

Humid weather gains most, because drying fresh air takes more energy than cooling it. Assumes the car is cooling
the cabin only; if the battery shares the compressor, the measured 651 W includes that.

## v0.4: what does recirculating cabin air save in winter?
**About 38% of heating power for a driver alone, 24% with two people, and nothing with four**, if CO2 is to stay
at or below 1000 ppm. This is a calculation for 0 C outside and 22 C inside, not a measurement.

![v0.4](../figures/v0.4.png)

| People | Air recirculated | Heating power, once settled | Saving | Saving over a 30-min cold trip |
|---|---|---|---|---|
| 1 | 72% | 1650 to 1030 W | 38% | 27% |
| 2 | 44% | 1575 to 1194 W | 24% | 17% |
| 3 | 17% | 1500 to 1357 W | 10% | 7% |
| 4 | 0% | 1425 W | 0% | 0% |

*(Corrected in v0.8.1: extra passengers' body heat is now counted.)*

With four people CO2 settles slightly over the limit (about 1070 ppm) even on full fresh air.

**How sure is this? Not very.** For one person the saving runs from **0% to 63%** across plausible heat losses,
mostly because nobody published how this car's loss splits between walls and fresh air.
At 90% recirculation CO2 passes 2000 ppm and the side windows are predicted to fog.

**Fair comparison:** controller, weather, trip, start and car are identical; only the air setting changes.
The original thesis reported 44% by comparing two different controllers. A similar-looking number here does
not make that result right.

**Inputs that are assumed or borrowed:** wall loss 36 W per C (published EV cabin model, varied 25-50),
CO2 18.75 L/h per person (published cabin studies), water 50 g/h per person, 80% outside humidity, glass heat
transfer, no air leaks. The heater's water loop is left out, so warm-up speed is not reported.

### Second car check
**Withdrawn in v0.8:** US battery-only i3s came with a heat pump, so this measures electricity, not heat, and cannot confirm
the figure below.

Climate power of an Argonne-tested 2014 i3, taken from battery power while stopped (`argonne_check.py`).
[Test written first](v0.4-test.md).

| Lab temperature | W per degree | Settled part only | TUM car |
|---|---|---|---|
| -18 C | 92 | 84 | 75 (40-97) |
| -7 C | 90 | 60 | |
| +1 C | 86 | 59 | |

It passed both pre-set marks, but re-warming after a pause inflates the first column. The settled column was
worked out afterwards. Consistent with TUM, not a precise confirmation.

## v0.3: warm starts (did not pass its test)
v0.2 ran too hot when the car was already warm. v0.3 lets the seats and trim lose heat outside, and works
out their starting temperature from the previous trip and the time parked. The test was
[written down before fitting](v0.3-test.md). It is cross-validation, leaving out one day at a time,
because v0.2 had used up the held-out trips.

![v0.3](../figures/v0.3.png)

| Typical error (median RMSE) | v0.2 | v0.3 | Pass mark | |
|---|---|---|---|---|
| 13 warm trips | 3.12 C | 2.58 C | 1.5 C or less | **fail** |
| 23 cold trips | 1.32 C | 1.45 C | 1.42 C or less | **fail** |
| Worst of three back-to-back trips | 3.67 C | 3.61 C | under 2.5 C | **fail** |

**What we learned** (`holding_power.py`, done afterwards): on 12 longer trips, holding temperature took
75 W per degree above outside at the median, but anywhere from 40 to 97. One fixed heat loss cannot fit that.
Changing fresh-air flow is the likely cause, but airflow was not recorded, so this is not proven.

**Decision:** v0.2 is kept, for cold starts only. Its fitted loss (37 W per degree) is about half the measured
holding value, so it must not be used for energy figures; those use the measured 75, with the 40-97 range.

## v0.2: splitting the cabin into parts (did not pass its test)
Given heater power, outside temperature, speed and starting temperatures, the model predicts cabin air
temperature in a BMW i3 on winter days it was not fitted to. The test was
[written down before fitting](v0.2-test.md).

![v0.2](../figures/v0.2.png)

| Model | Typical error, 11 unseen trips (median RMSE) |
|---|---|
| Always 22 C | 3.76 C |
| One temperature | 2.30 C |
| + coolant loop | 3.06 C |
| + interior | 2.29 C |
| **+ shell/glass (the one under test)** | **1.99 C** |
| + estimated sun | 1.98 C |

| Pass mark | Result |
|---|---|
| Error of 1.5 C or less | 1.99 C, **fail** |
| At least 20% better than one temperature | 13%, **fail** |

**What works:** on five of the eight cold starts the air + interior model is within 1.4 C.
**What does not:** the three trips that began with a warm car run 4.5 to 6.8 C out, always too hot.

**Likely reasons** (`v0_2_diagnosis.py`, training days only, done after the test):
- The model learned a heat loss of 37 W/K. Holding temperature on the road takes about 74 W/K. Most
  training trips are short cold starts, where lost heat and stored heat look alike.
- Fixing the loss at 74 helped the one training trip begun right after another (5.15 to 3.14 C) but made
  the typical trip slightly worse (1.82 to 1.95 C), so this is only part of it.
- Not measured: seat and dashboard temperature at the start, fan airflow, fresh/recirculated air share.

**Limits:** one car, winter only. Sunlight is estimated from sun height and a weather note.
The shell cannot be separated from these trips; its fitted values are not physical.
The held-out trips have now been used and cannot serve as a fresh test again.

## v0.1: one temperature, parked car
A one-temperature model reached 1.09 C on the unseen end of one cool-down, but its time constant moved
between 76 and 176 minutes depending on the window used. Its data are mostly surface sensors.
Details: [docs/v0.1-explained.md](v0.1-explained.md), [figure](../figures/v0.1.png).
