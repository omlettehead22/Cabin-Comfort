# Roadmap

**The question:** what does comfort in a car cabin cost in energy, and what does recirculating air really save?

```mermaid
flowchart LR
  A["v0.1 to v0.3<br/>Predict cabin temperature<br/><i>works from cold only</i>"] --> B["v0.4<br/>Winter recirculation"]
  B --> C["v0.5<br/>Summer cooling"]
  C --> D["v0.6<br/>Range and comfort"]
  D --> E["v0.7<br/>Try-it-yourself calculator<br/><b>we are here</b>"]
  E --> F["v1.0<br/>Final report, repo public"]
  F --> G["v1.1 to v1.3<br/>Better data, second car"]
  G --> H["v2.0<br/>Model checker for<br/>cabin engineers"]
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

## Left to finish
- **v1.0, final report.** One short write-up, a two-minute spoken summary, then make the repo public.
  It goes public only when the author can explain the main results without notes.

## After v1.0: a tool for cabin engineers (proposed)
**For:** engineers building cabin recirculation and comfort models, starting with small EV and HVAC suppliers, start-ups
and university teams. **Job:** find out how accurate their model is on real cars, and where it goes wrong.

It does not compete with full simulation suites. It sits beside them: bring your model's predictions, get them scored.

| Version | What it adds | Done when |
|---|---|---|
| v1.1 | Fresh-air and recirculation measurements from published tests | the 0-63% saving range is clearly narrower, or we know it cannot be |
| v1.2 | A second car, and the known errors fixed (heater water loop, cold-weather losses) | heater energy within 10% on trips not used for fitting |
| v1.3 | Prototype checker: upload predictions as CSV, get errors by condition beside our reference model | three engineers have tried it on their own model |
| v2.0 | First product version, shaped by what those engineers said | someone uses it twice without being asked |

**Stop or rethink if** nobody in ten conversations has this problem, or no usable airflow data can be found or measured.

**Open points:** licence (none chosen, all rights reserved), and whether each dataset may be used commercially.
PackTherm comes first; this is a side project.

## Finding your way around
| If you want... | Open |
|---|---|
| To try your own settings | [calculator/index.html](calculator/index.html) |
| The answers | [README.md](README.md) |
| Every check, version by version | [docs/results-by-version.md](docs/results-by-version.md) |
| What changed and when | [PROGRESS.md](PROGRESS.md) |
| Any version in plain words | `docs/v0.X-explained.md`, starting with [v0.4](docs/v0.4-explained.md) |
| The pass marks and whether they were met | `docs/v0.X-test.md` |
| The original plan and data sources | [docs/design.md](docs/design.md) |
| The charts | `figures/` |
| To rerun a version | `v0_1.py` to `v0_6.py` |
| The physics | `cabin/`: `recirculation.py` (winter), `cooling.py` (summer), `range.py`, `comfort.py` |
| Checks on the code | `tests/` |
