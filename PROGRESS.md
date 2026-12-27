# Progress log

Newest first. Each version has its test written before the result, and failures stay in.

## v0.8, in progress: more cars
- 27 Dec 2026: found matching Argonne lab data for six more electric cars. [Test written](docs/v0.8-test.md) before opening it.
- Found a measured recirculation saving on a Nissan Leaf (25-30% heating, 20% cooling). Lower than ours; README corrected.
- The final report is on hold until the model has been checked on more cars.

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
- Heat loss checked against a second BMW i3 (Argonne lab). Roughly consistent.

## v0.3, 26 Dec 2026: warm starts. Failed its test
- Estimating how warm the seats are at the start helped a little (3.12 to 2.58 C), not enough (1.5 C).
- Found that the heat needed to stay warm varies from 40 to 97 W per C between trips.

## v0.2, 23 Dec 2026: cabin split into parts. Failed its test
- 1.99 C typical error on unseen trips against a 1.5 C mark. Usually good from cold, too hot if already warm.

## v0.1, 15 Dec 2026: one temperature, parked car
- One temperature is not enough: the fitted time constant moved between 76 and 176 minutes.

Versions up to v0.4 were built before this repository existed, so they arrive in one commit.
