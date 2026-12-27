# Progress log

Newest first. Each version has its test written before the result, and failures stay in.

## v0.12, 27 Dec 2026: windscreen misting
- [Test](docs/v0.12-test.md) written before reading a windscreen sensor we had missed in the Bolt data. Three of four checks failed.
- Found out why: above 60 mph the lab's outside-air sensor reads 3-6 C warm on both cars. With the cars' own sensors the glass sits 16% of the way to cabin temperature at any speed.
- The planner uses the measured glass and recirculates less in frost. Open-road heat need corrected from 92 to 87 W per C; motorway is no longer much worse.
- Passed: at 50% recirculation we calculate 15% saved, MAHLE measured 17% on a Bolt. [In plain words](docs/v0.12-explained.md).

## v0.11, 27 Dec 2026: winter savings corrected
- Found a second vehicle measured with recirculation on and off. Both saved 25-30% with all air recirculated; we calculated 43%. Winter savings are now scaled by 0.62:
  22% for a driver alone at 0 C (was 35%), 14% for two (was 23%). [In plain words](docs/v0.11-explained.md).
- The corrected model gives 21% for heat recovery, against MAHLE's claimed 20%. The old one gave 34%.
- Corrected: a fogging result we called a test was a simulation.

## v0.10, 27 Dec 2026: recirculation planner
- New page, [planner/index.html](planner/index.html): how many minutes in ten to recirculate, held back by CO2 and window fogging. [In plain words](docs/v0.10-explained.md).
- Found that switching speed matters: at 0 C a driver alone saves 23% with a button pressed every ten minutes, 35% if the car switches every minute. The earlier
  savings tables assume the second, and the README now says so.
- Not checked against a real car. Fogging advice in hard frost is optimistic.

## v0.9.3, 27 Dec 2026: recirculation, permissions, industry
- Airflow now comes from measurements in real cars, and a car is never treated as sealed. Our 35% winter saving fits inside the 24-49% the evidence allows.
  [In plain words](docs/v0.9.3-explained.md).
- The saving itself is still not measured. [A one-day test](docs/recirculation-experiment.md) with one electric car would do it.
- [Permissions](docs/data-permissions.md): the Munich data is fine for a product. Argonne's page does not mention commercial use, so ask first.
- [Industry](docs/industry.md): the problem is real, demand for our tool is unproven. A recirculation planner fits better than a checker alone.

## v0.9.2, 27 Dec 2026: open issues
- [Test](docs/v0.9.2-test.md) written first; all three checks failed, and each told us what to do.
- **Fixed:** separate heat loss for town (80 W per C) and open road (92). A cold start now has a price: 1.3-2.7 city miles at 0 C.
- **Corrected:** summer savings scaled to two real cars, so 35 C goes from 33% to 15%.
- **Still open:** how much the sun adds, and a direct measurement of recirculation. Neither can be settled with the data we have.
- One file, `cabin/current.py`, now holds the current best model; the calculator is a copy of it.

## v0.9 and v0.9.1, 27 Dec 2026: cars with a thermometer inside. Failed all five checks, but explained why
- [Test](docs/v0.9-test.md) committed before opening the 2019 Leaf Plus and 2020 Bolt data. All five marks missed.
- **Cause:** an hour after a cold start, cars are still soaking up heat. Fully warm, both need 79-83 W per degree in town, close to our 75.
  This corrects v0.8, which blamed the difference on the cars.
- **v0.9.1:** a new warm-up model predicts the Bolt at a temperature it was not fitted to within about 2 C (old model: 22 C out). It does not
  transfer between cars (4-5 C).
- Heat-pump figures confirmed on a real car. Sun and recirculation are still open. [In plain words](docs/v0.9-explained.md).

## v0.8.1 to v0.8.3, 27 Dec 2026: tidying up before v0.9
- **v0.8.1, mistakes fixed.** Winter heating ignored the body heat of extra passengers, which summer counted: with two people the saving
  goes from 23% to 24%, a driver alone is unchanged. Calling the winter savings "probably too high" rested on one car, so that is withdrawn.
- **v0.8.2, heater choice.** Pick plain electric or heat pump in the [calculator](calculator/index.html). [Types and cars](docs/heaters.md).
  It helps a little: typical error at -7 C goes from 33% to 28%.
- **v0.8.3, published models.** [Compared](docs/v0.8.3-explained.md) our recirculation savings with six studies. Winter: published work
  suggests 26-48%, ours is 38%. Summer: two measured cars saved about half of what we calculate.

## v0.8, 27 Dec 2026: six more cars. Failed two of three checks
- [Test](docs/v0.8-test.md) written before opening the data. The i3's heat loss does not travel: at -7 C cars used 29 to
  112 W per degree, mostly depending on whether they have a heat pump. An unseen car is missed by 47%.
- Cooling power, model unchanged, was within 27% for all six new cars, though a plain average does nearly as well.
- **Withdrawn:** v0.4's check on a second BMW i3. That car very probably has a heat pump, so it could not confirm our heat loss.
- Found a measured recirculation saving on a Nissan Leaf (25-30% heating, 20% cooling), lower than ours. README and calculator now say so.
- Added a [reference list](docs/references.md). The final report stays on hold.

## v0.7, 26 Dec 2026: calculator
- [One web page](calculator/index.html): pick weather, people, air setting and thermostat; see range, CO2, comfort and
  fogging, with the uncertainty beside the answer. All three [checks](docs/v0.7-test.md) passed.
- README rewritten around the results; version detail moved to [its own page](docs/results-by-version.md).

## v0.6, 26 Dec 2026: range and comfort
- [Test](docs/v0.6-test.md) committed first; two of four marks passed. Heater energy per trip within 16%, but the total
  is 12% low, and range losses are underestimated below about -5 C.
- At 0 C, city range falls from 119 to 77 miles. Recirculation gives 12 back with almost no change in comfort.
- Added the [roadmap](ROADMAP.md).

## v0.5, 26 Dec 2026: summer cooling
- [Test](docs/v0.5-test.md) committed first. Predicted 827 W of cooling power, measured 651 W in a hot lab: two of
  three marks passed. The failed one suggests the model leans too heavily on fresh air.
- Recirculation saves about 33% on a hot sunny day for a driver alone, most in humid weather (45%), and backfires
  below about 23 C. Calculated, wide ranges.

## v0.4, 26 Dec 2026: recirculation in winter
- Same controller, weather and car, changing only the air setting: about 38% less heating power for a driver
  alone at 0 C with CO2 at 1000 ppm, 23% with two people, none with four. Calculated, range 0-63%.
- Heat loss checked against a second BMW i3 (Argonne lab). Roughly consistent. *(Withdrawn in v0.8: probably a heat-pump car.)*

## v0.3, 26 Dec 2026: warm starts. Failed its test
- Estimating how warm the seats are at the start helped a little (3.12 to 2.58 C), not enough (1.5 C).
- Found that the heat needed to stay warm varies from 40 to 97 W per C between trips.

## v0.2, 23 Dec 2026: cabin split into parts. Failed its test
- 1.99 C typical error on unseen trips against a 1.5 C mark. Usually good from cold, too hot if already warm.

## v0.1, 15 Dec 2026: one temperature, parked car
- One temperature is not enough: the fitted time constant moved between 76 and 176 minutes.

Versions up to v0.4 were built before this repository existed, so they arrive in one commit.
