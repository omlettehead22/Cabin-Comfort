"""v0.4: the same car, controller and weather, with only the recirculated share of air changed.
A calculation, not validated: no public data here records airflow, CO2 or humidity in this car."""
from dataclasses import dataclass
import numpy as np

RHO_CP = 1.2 * 1.006            # W per C for each L/s of fresh air
CO2_PERSON = 18.75 / 3600       # L/s, rate used by published cabin studies
CO2_OUTSIDE = 420.0             # ppm
WATER_PERSON = 50 / 3600        # g/s, assumed
OUTSIDE_RH = 0.8                # assumed
H_INSIDE, H_OUTSIDE = 10., 40.  # W/m2 per C at the glass, assumed (town speed, no defrost jet)
AIR_KG = 3.6
PERSON_HEAT = 75.0              # W, assumed. The measured loss already includes the driver's, so only extra people count.


@dataclass
class Cabin:
    total_loss: float = 75.     # W per C on fresh air, measured from TUM trips (40-97)
    wall_loss: float = 36.      # W per C, from a published EV cabin model; varied in v0_4.py
    air_c: float = 3.6e3        # J per C
    interior_c: float = 50.6e3  # J per C, from v0_2_diagnosis.py (loss fixed from steady driving)
    interior_ua: float = 99.7   # W per C, same source
    heater_max: float = 5500.   # W

    @property
    def fresh_max(self):
        """Fresh air with no recirculation, L/s."""
        return max(self.total_loss - self.wall_loss, 0) / RHO_CP


def saturation(T):
    """Water in saturated air, g per kg."""
    p = 610.94 * np.exp(17.625 * T / (T + 243.04))
    return 622 * p / (101325 - p)


def dew_point(w):
    p = np.asarray(w) * 101325 / (622 + np.asarray(w))
    x = np.log(p / 610.94)
    return 243.04 * x / (17.625 - x)


def glass_temperature(outside, inside, share=H_INSIDE / (H_INSIDE + H_OUTSIDE)):
    """share: how far the glass sits from outside to inside. 0.20 was assumed until v0.12; the current model passes the measured 0.16."""
    return outside + (inside - outside) * share


def fresh_for_co2(people, limit):
    """Fresh air (L/s) that holds CO2 at the limit once settled."""
    return people * CO2_PERSON / ((limit - CO2_OUTSIDE) * 1e-6)


def share_for_co2(cabin, people, limit=1000):
    """Largest recirculated share that keeps CO2 at or below the limit."""
    return max(0.0, 1 - fresh_for_co2(people, limit) / cabin.fresh_max) if cabin.fresh_max else 0.0


def settled(cabin, outside, recirculated, people=1, target=22., glass=.2):
    fresh = cabin.fresh_max * (1 - recirculated)
    water = OUTSIDE_RH * saturation(outside) + people * WATER_PERSON / (fresh * 1.2e-3)
    heat = (cabin.wall_loss + RHO_CP * fresh) * (target - outside) - PERSON_HEAT * (people - 1)
    return dict(heat=max(heat, 0), fresh=fresh,
                co2=CO2_OUTSIDE + people * CO2_PERSON / fresh * 1e6, water=water,
                fog_margin=glass_temperature(outside, target, glass) - dew_point(water))


def drive(cabin, outside, recirculated, people=1, minutes=30, target=22., dt=1.0, start=None):
    """Cold start with a thermostat (proportional + integral), identical for every air setting."""
    n = int(minutes * 60 / dt) + 1
    fresh = cabin.fresh_max * (1 - recirculated)
    loss = cabin.wall_loss + RHO_CP * fresh
    extra = PERSON_HEAT * (people - 1)
    air, inn, co2, w, heat = (np.empty(n) for _ in range(5))
    air[0] = inn[0] = outside if start is None else start
    co2[0], w[0], heat[0] = CO2_OUTSIDE, OUTSIDE_RH * saturation(outside), 0
    integral = 0.0
    flow = fresh * 1.2e-3 / AIR_KG  # air changes per second
    k1, k2 = cabin.air_c / dt, cabin.interior_c / dt
    keep = np.exp(-flow * dt)
    for k in range(1, n):
        e = target - air[k - 1]
        want = 1000 * e + integral
        heat[k] = min(max(want, 0), cabin.heater_max)
        if want == heat[k]:  # stop the integral growing while the heater is at its limit
            integral += 5 * e * dt
        # Implicit step for air and interior together.
        g = cabin.interior_ua
        m = g / (k2 + g)
        c = k2 * inn[k - 1] / (k2 + g)
        air[k] = (k1 * air[k - 1] + heat[k] + extra + loss * outside + g * c) / (k1 + loss + g * (1 - m))
        inn[k] = c + m * air[k]
        for x, out, gain in ((co2, CO2_OUTSIDE, people * CO2_PERSON / fresh * 1e6),
                             (w, w[0], people * WATER_PERSON / (fresh * 1.2e-3))):
            end = out + gain
            x[k] = end + (x[k - 1] - end) * keep
    return dict(air=air, interior=inn, co2=co2, water=w, heat=heat, dt=dt, energy=heat[1:].sum() * dt)
