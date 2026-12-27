# Roadmap

**The question:** what does comfort in a car cabin cost in energy, and what does recirculating air really save?

```mermaid
flowchart LR
  A["v0.1 to v0.3<br/>Predict cabin temperature<br/><i>works from cold only</i>"] --> B["v0.4 to v0.6<br/>Recirculation, summer,<br/>range and comfort"]
  B --> C["v0.7<br/>Calculator"]
  C --> D["v0.8<br/>Six more cars<br/><i>heating differs by heater type</i>"]
  D --> E["v0.9<br/>Newer cars with measured<br/>cabin temperature<br/><i>cars take over an hour to warm</i>"]
  E --> P["v0.10 and v0.11<br/>Recirculation planner,<br/>savings matched to two vehicles"]
  P --> F2["v0.12<br/>Windscreen misting<br/><i>glass temperature measured</i>"]
  F2 --> F["v1.0<br/>Model checker"]
  F --> G["Show it to engineers"]
```

## Where it stands
| Version | Question | Outcome |
|---|---|---|
| v0.1 | Is one temperature enough? | No |
| v0.2 | Does splitting the cabin fix it? | Partly: usually good from cold, failed its test |
| v0.3 | Can warm starts be fixed? | No. Found that heat loss varies 40-97 W per C |
| v0.4 | What does recirculation save in winter? | About 38% for a driver alone (0-63%) |
| v0.5 | And in summer? | About 33% on a hot day (0-58%); 2 of 3 checks passed |
| v0.6 | What is that in miles and comfort? | 0 C cuts city range from 119 to 77 miles; recirculation returns 12 |
| v0.7 | Can anyone try it? | Yes, a one-page calculator that matches the Python model |
| v0.8 | Do the numbers hold for other cars? | Heating no (2 of 3 checks failed), cooling roughly |
| v0.8.2 | Does knowing the heater type help? | A little: typical error 33% to 28% |
| v0.8.3 | Do published studies agree on savings? | Winter yes (26-48%, ours 38%), summer no: two cars saved half as much |
| v0.9 | Do cars with a cabin thermometer agree? | All five checks failed. Cause: cars were not warm after an hour. Fully warm, 79-83 W per degree against our 75 |
| v0.9.1 | Can warm-up be predicted? | Yes for the same car in other weather (about 2 C), no for a different car (4-5 C) |
| v0.9.2 | Can the open issues be closed? | Cold starts and speed: yes. Summer savings: scaled to two real cars. Sun and recirculation: need new data |
| v0.9.3 | Is the recirculation saving believable? | 35%, inside the 24-49% that measured airflow allows. Lowered to 22% in v0.11 |
| v0.10 | How long should you recirculate? | A planner page. At 0 C alone: 5 minutes in 10, 75 to 79 miles. Automatic switching reaches 82 (v0.11 figures) |
| v0.11 | Do real vehicles save that much? | No. Two saved 25-30% where we said 43%. Corrected: 22% for a driver alone at 0 C |
| v0.12 | When does the windscreen mist? | Glass sits 16% of the way to cabin temperature, measured. Three of four checks failed first, because the lab's air sensor reads warm at speed |

## Where it is going
**A tool for engineers who build cabin recirculation and comfort models:** bring your model's predictions, see how
accurate they are against real cars, and where they go wrong. It sits beside full simulation suites, not against them.

| Version | What it adds | Done when |
|---|---|---|
| If a car turns up | Recirculation measured, on and off: [the plan](docs/recirculation-experiment.md) | our model predicts the saving within 10 points |
| Next | Argonne's answer on commercial use: [permissions](docs/data-permissions.md) | written reply |
| v1.0 | A working checker (the planner half is done, v0.10): upload predictions, get errors by condition, beside our own model | it runs end to end on someone else's model format |
| Alongside | Summer savings | the same one-car test on a hot day |
| After | Show it to engineers, then build around what they say | someone uses it twice without being asked |

The written report is on hold; say when you want it. Nobody is approached until v1.0 works.

**We said we would rethink if v0.8 showed cars differ too much to predict. It did, for heating.** So the tool will not offer one
average car. It will ask for the heater type and compare a model with similar cars. v0.9 adds a second rule:
ask for one warm-up test of the user's own car, because a fitted warm-up model does not transfer between cars.

**Decided 27 Dec 2026: if Argonne does not allow commercial use, this stays a portfolio project.** Then the recirculation planner (built in v0.10) is the
finished piece, the checker and the engineer interviews are dropped, and non-commercial data (such as Xiaomi's road tests) can be considered.

**Rethink again if** no usable airflow data can be found or measured: the recirculation saving stays unproven without it.
**Open points:** licence (none chosen, all rights reserved), and whether each dataset may be used commercially.
PackTherm comes first; this is a side project.

## Finding your way around
| If you want... | Open |
|---|---|
| The current best model | `cabin/current.py` |
| How long to recirculate | [planner/index.html](planner/index.html), rules in `cabin/planner.py` |
| To try your own settings | [calculator/index.html](calculator/index.html) |
| The answers | [README.md](README.md) |
| Every check, version by version | [docs/results-by-version.md](docs/results-by-version.md) |
| What changed and when | [PROGRESS.md](PROGRESS.md) |
| Any version in plain words | `docs/v0.X-explained.md`, starting with [v0.4](docs/v0.4-explained.md) |
| The pass marks and whether they were met | `docs/v0.X-test.md` |
| The original plan and data sources | [docs/design.md](docs/design.md) |
| The papers and data behind it | [docs/references.md](docs/references.md) |
| The charts | `figures/` |
| Which heater does what | [docs/heaters.md](docs/heaters.md) |
| To rerun a version | `v0_1.py` to `v0_6.py`, `v0_8.py`, `v0_9.py`, `v0_9_1.py`, `v0_9_2.py`, `v0_9_3.py`, `v0_10.py`, `v0_11.py`, `v0_12.py` |
| The physics | `cabin/`: `recirculation.py` (winter), `cooling.py` (summer), `range.py`, `comfort.py`, `cars.py` (the seven lab cars), `heaters.py`, `instrumented.py` and `warmup.py` (v0.9) |
| Checks on the code | `tests/` |
