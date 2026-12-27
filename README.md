# What does comfort in a car cabin cost?

**At 0 C, heating a small electric car can cut its city range from about 119 miles to 75 with a plain electric heater, or 96 with a
heat pump. Reusing cabin air gives back about 7 or 4 of those miles, if the car controls it automatically.** For a driver alone, calculated for a BMW i3-sized battery.

A rebuild of my 2024 undergraduate thesis, checked against nine real electric cars. **Work in progress: v0.12 done. Not a product yet.**
Built with AI assistance.

![Range](figures/range.png)

**Try it:** download either page and open it in a browser. No installation.
- [Recirculation planner](planner/index.html): how long to leave the recirculation button on, given CO2 and window fogging
- [Calculator](calculator/index.html): what any setting costs in range

## Results

**Driving range, driver alone, cabin already warm or cool**

| Conditions | Climate power | City range | Open-road range |
|---|---|---|---|
| Heating and cooling off | 0 W | 119 miles | 100 miles |
| 0 C, plain electric heater, fresh air | 1760 W | 75 | 82 |
| 0 C, plain electric heater, 72% of air recirculated | 1380 W | 82 | 85 |
| 0 C, heat pump, fresh air | 720 W | 96 | 92 |
| 0 C, heat pump, 72% recirculated | 570 W | 100 | 93 |
| 35 C and sunny, fresh air | 911 W | 91 | 91 |
| 35 C and sunny, 72% recirculated | 771 W | 95 | 92 |

Climate power is for town. **Starting from cold costs about 1.3 to 2.7 more city miles at 0 C** with a plain heater, once per start, to warm the car through.

[How the two heaters differ, and which cars have them](docs/heaters.md).

**What recirculation saves** while keeping CO2 at or below 1000 ppm

| Conditions | Driver alone | Two people |
|---|---|---|
| Winter, 0 C, town | 22% | 14% |
| Mild, 26 C, 50% humidity | 10% | 6% |
| Humid, 32 C, 75% | 21% | 12% |
| Hot, 35 C, 45% | 15% | 9% |
| Hot and dry, 42 C, 20% | 12% | 7% |

These need a car that switches the flap by itself every minute or so. **A driver pressing a button every ten minutes gets less:** at 0 C about 14% alone and 4% with a
passenger, because CO2 climbs while the button is on. At 0 C and below, misting windows set a lower limit than CO2. [How the planner works](docs/v0.10-explained.md).

**These are calculated, then scaled to real vehicles.** With the air fully recirculated, heating used 25% less in a truck cab and 25-30% less in a parked Nissan Leaf.
Our own calculation said 43%, so since v0.11 winter savings are scaled to match, as summer savings already were ([why](docs/v0.11-explained.md)). Two vehicles each is thin
evidence, and we have not measured it ourselves. One check came later: at 50% recirculation MAHLE measured about 17% less heater energy on a Bolt, and we calculate 15%. "Fresh air" here means 32 litres a second, what we infer for the test cars.

The chart below compares published savings with our model **before** both corrections.

![Published savings beside ours](figures/v0.8.3.png)

**A car takes well over an hour to warm through**

![Two cars with a cabin thermometer](figures/v0.9.png)

An hour after a cold start, seats and body are still soaking up heat, so heating costs more than the table above. Fully warm, two cars we had not
used before needed 79-83 W per degree in town, close to the 75 W we had been using. A new warm-up model, fitted to one cold test, predicts the same car in
other weather to about 2 C, but does not transfer to a different car. [In plain words](docs/v0.9-explained.md).

**Heat pumps use far less electricity, except in deep cold.** At -7 C, five heat-pump cars used 29-72 W per degree and four with plain heaters 88-112 W, all
about an hour in. At -18 C the one we could check switched its heat pump off. [Seven earlier cars](docs/v0.8-explained.md).

**Also found**
- Staying warm takes about 80 W for each degree above outside in town, 87 W at 48 mph and 83-97 W at 65 mph. Single trips vary from 40 to 97 W.
- More passengers means less saving: each person needs about 9 litres of fresh air a second. With four, there is none.
- Each degree on the thermostat costs about 1.3 city miles at 0 C.
- Recirculating backfires when it is cooler than about 23 C outside and the car needs cooling.

## How far to trust this

| Check against real cars | Mark set beforehand | Result |
|---|---|---|
| Heater energy per trip, 23 cold-start trips | 20% or less | 16%, **pass** |
| Total heater energy over those trips | within 10% | 12% too low, **fail** |
| City energy use in a cold lab, +2, -7 and -18 C | within 15% | -5%, -16%, -25%, **fail** (and that car probably had a heat pump) |
| Cooling power in a hot lab | within 30% | predicted 827 W, measured 651 W, **pass** |
| Split of summer heat against a published model | 20-47% each | fresh air 52%, **fail** |
| Heating power of six other cars, from the i3 figure | four within 25% | one, **fail** |
| Heating power of a car not seen before | within 20% | 47% out, **fail** |
| Heating power, two cars with cabin thermometers | three quarters within 25% | 2 of 4, **fail**; 4 of 4 later the same day, not scored |
| Warm-up model carried from one car to another | 20% or less | 42%, **fail** |
| Cabin temperature on a cold start, old model | 3 C or less | 13-22 C, **fail** |
| Heating saved by full recirculation, two real vehicles | set afterwards | calculated 43%, measured 25-30%: **too high, now corrected** |
| Heating saved at 50% recirculation, MAHLE's Bolt | within 5 points | 15% against 17%, **pass** |
| Windscreen temperature, eight cold runs | 6 of 8 within 3 C | 4 of 8, **fail**; all eight within 1.5 C once the outside temperature was corrected, not scored |
| Cooling power, the same two cars | three quarters within 30% | 2 of 3, **fail** |
| Cooling power of six other cars | four within 30% | all six, **pass**, but it barely tells cars apart |
| Heat loss of a second BMW i3 | within 25% | **withdrawn**: that car very probably has a heat pump |
| Cabin temperature over a trip, v0.2 | 1.5 C or less | 1.99 C, **fail** |
| Warm-start fix, v0.3 | 1.5 C or less | 2.58 C, **fail** |

In short: **the direction is solid, the exact percentages are not.** Real winter range is worse than shown, especially
below -5 C. The biggest unknown is how much heat leaves with the air and how much through the walls, because no public
data for this car records airflow.

## Why rebuild it
The original model had reversed heating/cooling signs, a "PMV" that was a straight line on temperature,
and a recirculation saving (44%) that compared two different controllers. Its results should not be used.

## Find your way around
- [Planner](planner/index.html): how long to recirculate, and [how it decides](docs/v0.10-explained.md)
- [Calculator](calculator/index.html): try your own weather, passengers and air setting
- [Roadmap](ROADMAP.md): where this is going, and a guide to the files
- [Results by version](docs/results-by-version.md): every check in detail
- [Progress log](PROGRESS.md): what changed and when
- Plain-English explanations: [v0.4 recirculation](docs/v0.4-explained.md), [v0.5 summer](docs/v0.5-explained.md),
  [v0.6 range and comfort](docs/v0.6-explained.md), [v0.8 seven cars](docs/v0.8-explained.md),
  [v0.8.3 other people's models](docs/v0.8.3-explained.md), [v0.9 cabin thermometers](docs/v0.9-explained.md)
- [Heater types](docs/heaters.md)
- [References](docs/references.md), [may we use the data?](docs/data-permissions.md), [what the industry wants](docs/industry.md)

## Run it
1. BMW i3 trips (Steinstraeter, Buberger, Trifonov, TU Munich, CC BY 4.0, doi:10.21227/6jr9-5235):
   unzip `Measurement Data.zip` into `data/i3/`.
2. Sedan data (CC BY 4.0, doi:10.17632/8mfgd8w9rg.1): put `Thermal Cabin Database.xlsx` in `data/`.
3. Argonne tests: unzip `All_Data-2014_BMW_i3-BEV.zip` into `data/argonne/`. This data is from the Downloadable Dynamometer Database and was generated at the Advanced Mobility Technology Laboratory (AMTL) at
   Argonne National Laboratory under the funding and guidance of the U.S. Department of Energy (DOE).
   For v0.8, put the `Test Data.txt` files of each car's archive in `data/argonne_cars/`, one folder each: `i3`, `leaf13`,
   `focus`, `spark`, `bclass`, `egolf`, `soul`.
   For v0.9, put the 2 Hz climate columns of the 2019 Leaf Plus and 2020 Bolt "Extended Datasets" in `data/v09/leaf/` and `data/v09/bolt/`
   (made with `tools/pull_climate_columns.ps1` from the original downloads).
4. `pip install -r requirements.txt`
5. `python -m pytest`, `python v0_1.py`, `python v0_2.py`, `python v0_2_diagnosis.py`,
   `python v0_3.py`, `python holding_power.py`,
   `python argonne_check.py`, `python v0_4.py`, `python v0_5.py`, `python v0_6.py`,
   `python v0_8.py`, `python v0_8_crosscheck.py`, `python v0_8_2.py`, `python v0_8_3.py`, `python v0_9.py`, `python v0_9_1.py`, `python v0_9_2.py`, `python v0_9_3.py`, `python v0_10.py`, `python v0_11.py`, `python v0_12.py`
