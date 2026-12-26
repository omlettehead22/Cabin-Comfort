# What does comfort in a car cabin cost?

A rebuild of my 2024 undergraduate thesis. **Work in progress: v0.4.** Built with AI assistance.

## Why rebuild it
The original model had reversed heating/cooling signs, a "PMV" that was a straight line on temperature,
and a recirculation saving that compared two different controllers. Its results should not be used.

## v0.4: what does recirculating cabin air save in winter?
**About 38% of heating power for a driver alone, 23% with two people, and nothing with four**, if CO2 is to stay
at or below 1000 ppm. This is a calculation for 0 C outside and 22 C inside, not a measurement.

![v0.4](figures/v0.4.png)

| People | Air recirculated | Heating power, once settled | Saving | Saving over a 30-min cold trip |
|---|---|---|---|---|
| 1 | 72% | 1650 to 1030 W | 38% | 27% |
| 2 | 44% | 1650 to 1269 W | 23% | 16% |
| 3 | 17% | 1650 to 1507 W | 9% | 6% |
| 4 | 0% | 1650 W | 0% | 0% |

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
Climate power of an Argonne-tested 2014 i3, taken from battery power while stopped (`argonne_check.py`).
[Test written first](docs/v0.4-test.md).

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
[written down before fitting](docs/v0.3-test.md). It is cross-validation, leaving out one day at a time,
because v0.2 had used up the held-out trips.

![v0.3](figures/v0.3.png)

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
[written down before fitting](docs/v0.2-test.md).

![v0.2](figures/v0.2.png)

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
Details: [docs/v0.1-explained.md](docs/v0.1-explained.md), [figure](figures/v0.1.png).

## Run it
1. BMW i3 trips (Steinstraeter, Buberger, Trifonov, TU Munich, CC BY 4.0, doi:10.21227/6jr9-5235):
   unzip `Measurement Data.zip` into `data/i3/`.
2. Sedan data (CC BY 4.0, doi:10.17632/8mfgd8w9rg.1): put `Thermal Cabin Database.xlsx` in `data/`.
3. Argonne tests: unzip `All_Data-2014_BMW_i3-BEV.zip` into `data/argonne/`. This data is from the Downloadable
   Dynamometer Database (http://www.transportation.anl.gov/D3/) and was generated at the Advanced Powertrain
   Research Facility (APRF) at Argonne National Laboratory under the funding and guidance of the U.S.
   Department of Energy (DOE).
4. `pip install -r requirements.txt`
5. `python -m pytest`, `python v0_1.py`, `python v0_2.py`, `python v0_2_diagnosis.py`,
   `python v0_3.py`, `python holding_power.py`,
   `python argonne_check.py`, `python v0_4.py`
