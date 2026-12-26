# Roadmap

**The question:** what does comfort in a car cabin cost in energy, and what does recirculating air really save?

```mermaid
flowchart LR
  A["v0.1 to v0.3<br/>Predict cabin temperature<br/><i>works from cold only</i>"] --> B["v0.4<br/>Winter recirculation"]
  B --> C["v0.5<br/>Summer cooling"]
  C --> D["v0.6<br/>Range and comfort"]
  D --> E["v0.7<br/>Try-it-yourself calculator<br/><b>we are here</b>"]
  E --> F["v1.0<br/>Final report, repo public"]
  F -.-> G["Preheat while plugged in"]
  F -.-> H["Share cooling with the battery"]
  F -.-> I["Measure a real car"]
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

## Where it could go after v1.0
| Direction | Why | Builds on |
|---|---|---|
| **1. Preheat while plugged in** (recommended) | Warm the car on cheap mains power, not the battery, and save range | [Agile-Flex-Optimiser](https://github.com/omlettehead22/Agile-Flex-Optimiser) |
| 2. Cabin and battery sharing one cooling system | On hot days both want the same compressor | [PackTherm](https://github.com/omlettehead22/PackTherm) |
| 3. Measure a real car | A CO2, humidity and temperature logger would settle the largest unknown: how much heat leaves with the air | needs a car and a logger |

Pick one, not all three.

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
