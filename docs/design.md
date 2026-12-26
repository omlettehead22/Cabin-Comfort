# Car cabin comfort and energy: design

## Why
Rebuild the 2024 BITS thesis as a GitHub project its author can explain and defend.
Question: **what does cabin comfort cost in energy, and what does recirculation really save?**

## Goals
- A cabin model with air, interior and shell/glass as separate parts, including sunlight.
- Humidity and CO2, so recirculation shows its downside as well as its saving.
- PMV calculated to ISO 7730.
- Fresh air and recirculation compared under the same controller and the same weather.
- Energy use translated into EV range.
- Every stage checked against measurements or published results, with the error reported.

## Not doing
- 3D airflow (CFD), seat-by-seat comfort, human trials, hardware.

## Would count as failure
- Results the author cannot explain.
- Tuning to the same data used to claim accuracy.
- Presenting PMV as measured comfort.

## Approaches considered
| Approach | Trade-off |
|---|---|
| A. One cabin temperature | Quick, but weak validation |
| **B. Multi-part model (chosen)** | More work, defensible, links to EV range |
| C. 3D airflow (CFD) | Slow and hard to validate |

## Stages
Released as versions: v0.1 = stage 1, v0.2 = stage 2, v0.3 = the warm-start attempt,
v0.4 = winter recirculation (stages 3 and 4), v0.5 = summer cooling. v0.6 = comfort and range (stage 5).
What comes next is in ROADMAP.md.

Each ends with the author explaining it back before the next starts.

1. One temperature, parked car, heating up and cooling down.
2. Split into air, interior and shell/glass; add sunlight.
3. Add heating and cooling with one controller.
4. Add humidity, CO2 and recirculation.
5. Add PMV, then energy and EV range.
6. README, plots and a stated list of limits.

## Data
| Data | Used for | Limits |
|---|---|---|
| [Mendeley sedan temperatures](https://data.mendeley.com/datasets/8mfgd8w9rg/1), CC BY 4.0 | Stage 1 | Winter and spring only. Surface and console sensors; no cabin air, sunlight, humidity, A/C power or timestamps. Cannot validate energy. |
| [TUM BMW i3 trips](https://ieee-dataport.org/open-access/battery-and-heating-data-real-driving-cycles), CC BY 4.0 | Stages 2, 3 and 5 | 38 winter trips with added air sensors and heater power; 32 summer trips with A/C power but only the car's own cabin sensor. No sunlight, humidity, CO2, airflow or recirculation setting. |
| [Argonne D3](https://www.anl.gov/taps/electric-vehicle-testing) | Possible cooling check | Signals and access terms not yet checked. |
| [Argonne BMW i3 lab tests](https://www.anl.gov/node/66701) | v0.4 heat-loss check, v0.5 cooling | Battery power, speed and cell temperature only. No cabin temperature or heater power for the drives. Includes hot tests with 850 W/m2 solar lamps. |
| Published cabin studies (Torregrosa-Jaime 2015, Mendes 2024) | Later stages | Comparison with printed results, not raw data. |

## Choices made for you (change any)
- Python, so anyone can run it for free; `pythermalcomfort` for PMV.
- The old thesis text and code are not reused. The README says what was wrong and why it was rebuilt.

## Settled during the build
- Accuracy target per stage, set after seeing how noisy the data is and before fitting.
- Which data is used for fitting and which is held back for checking.
