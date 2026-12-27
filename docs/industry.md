# What the industry wants, and how this project could help. Researched 27 Dec 2026

**Short version.** The problem is real and money is being spent on it. We found no evidence that anyone wants to buy a model checker.

| Problem | Evidence | How strong |
|---|---|---|
| Cold weather cuts range | AAA 2026: 39% less. Norway's NAF, January 2026: 38% less on average | Strong, independent tests |
| Reuse cabin air without fogging or stale air | MAHLE launched a heat-recovery system in February 2026: about 20% less heating energy, nearly 10 km more at -7 C. Recent US patents cover recirculation control and cabin drying | Strong that suppliers care. MAHLE's figures are its own |
| Physical tests are slow and costly | One vendor quotes $250,000-500,000 for a prototype, another over $50,000 for a chamber test | Weak: both sell simulation |
| Cabin models are rarely checked on real cars | A review says comfort models lack large-scale validation. A 2022 paper had measured cooling data for only one of its cars | Moderate, academic |

**Who has the problem**
- Large suppliers (MAHLE, Valeo, Hanon, DENSO) and carmakers: they have their own climate chambers and data, so they need us least. *(Our judgement.)*
- Small simulation consultancies, EV start-ups, van and bus converters, university groups: they model cabins without a climate chamber. *(Our judgement; the people to ask first.)*

**From this model to something useful, in order**
1. **Recirculation planner.** For a given weather, number of people and heater: energy saved, CO2 and fogging risk for full fresh air, partial recirculation, CO2-controlled
   recirculation and heat recovery. The pieces exist in `cabin/current.py`. This is the closest match to what suppliers are working on.
2. **Model checker.** Upload predicted cabin temperature and power, compare with nine real cars.
3. **Our own measured data.** Recirculation on and off in the same car. We found none that is free to use commercially, so this is what others could not easily copy.

**Questions for five engineers, before building more than a small version**
- How do you decide how much air to recirculate today? What goes wrong?
- What do you check a cabin model against? What did that cost?
- If this gave you an answer in a minute, what would you still not trust?

Stop if none of the five would try it on their own work.

Sources: AAA via NPR (2026-05-01), https://www.npr.org/2026/05/01/nx-s1-5794657/aaa-electric-vehicle-batteries-range-summer-winter ;
NAF via Charjin, https://charjin.com/stories/ev-winter-range-tests-wltp-epa ;
MAHLE press release, 9 Feb 2026, https://www.mahle-powertrain.com/global/media/global_news/2026/02-heatx/20260209_mahle_pr_heatx-range-_en_final.pdf ;
US patents 12715270 and 12654513; prototype cost, https://vias3d.com/wp-content/uploads/2024/11/Climate-control_white-paper-CUSTOMER-FACING-edited.pdf ;
chamber cost, https://hindujatech.com/blog/designing-for-comfort-why-cabin-thermal-engineering-is-one-of-the-most-complex-challenges-in-vehicle-development ;
review of comfort models, https://www.researchgate.net/publication/382086943 ; 2022 paper, doi:10.3390/en15020441
