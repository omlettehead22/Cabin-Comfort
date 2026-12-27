# One-day test: measure the recirculation saving on a real car

> **On hold:** no car is available. v0.11 uses published measurements instead.

We found no data, free to use in a product, with the same electric car heated with recirculation on and off.

**You need:** one electric car, a CO2 logger, a temperature logger (inside and outside), and a way to read heater or battery power
(the car's energy screen filmed on a phone, or an OBD reader and app that shows it). A cold day, ideally below 5 C. One driver, or two people throughout.

**Safety:** parked outdoors, never in a garage. Watch the CO2 reading: open the doors at 2500 ppm, or sooner if anyone feels sleepy or unwell. Do not drive with recirculation held on.

1. Park out of the sun and wind. Set 22 C, a fixed fan speed, A/C button the same throughout. No seat heating.
2. **Warm up for two hours.** v0.9 showed that one hour is not enough.
3. Run four blocks of 40 minutes: fresh, recirculation, recirculation, fresh. That order cancels slow drift. Keep doors shut during a block, and air the car for 5 minutes between blocks.
4. In each block, log power, inside and outside temperature, and CO2 at least once a minute. Use only the last 20 minutes.

**What it gives**
- The saving, directly: average power per degree with recirculation, against without.
- Fresh airflow in each mode, from CO2: litres a second = 5200 x people / (inside ppm - outside ppm), once CO2 is steady.
- The split between walls and air, which is the one number our model still has to assume.

**Pass mark, set now:** our model should predict the measured saving within 10 percentage points, using the airflow measured from CO2.
One parked car is a start, not proof for every car or for driving.
