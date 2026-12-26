"""v0.5: settled summer cooling load, split into its parts. Rules: docs/v0.5-test.md."""
from dataclasses import dataclass
from cabin.recirculation import RHO_CP, WATER_PERSON, saturation

LATENT = 2450.0       # J per g of water condensed
PERSON_HEAT = 75.0    # W, assumed


@dataclass
class Summer:
    outside: float    # C
    rh: float         # 0-1
    sun: float        # W/m2


def humidity(T, rh):
    """Water in air, g per kg."""
    e = saturation(T)
    p = rh * e * 101325 / (622 + e)  # partial pressure, Pa
    return 622 * p / (101325 - p)


def load(cabin, s, recirculated, people=1, inside=22.2, aperture=1.0, cabin_rh=0.5):
    """Heat to remove, W. Negative 'fresh' means outside air is helping to cool."""
    fresh = cabin.fresh_max * (1 - recirculated)
    dT = s.outside - inside
    water = fresh * 1.2e-3 * (humidity(s.outside, s.rh) - humidity(inside, cabin_rh)) + people * WATER_PERSON
    q = dict(walls=cabin.wall_loss * dT, fresh=RHO_CP * fresh * dT, moisture=LATENT * max(water, 0),
             sun=aperture * s.sun, people=people * PERSON_HEAT)
    q["total"] = sum(q.values())
    return q
