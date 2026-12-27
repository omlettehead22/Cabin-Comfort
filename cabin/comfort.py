"""Comfort as PMV (ISO 7730): -3 cold, 0 neutral, +3 hot. Assumptions: docs/v0.6-test.md."""
from pythermalcomfort.models import pmv_ppd_iso
from cabin.recirculation import glass_temperature


def pmv(air, radiant, air_speed, rh, met, clo):
    return float(pmv_ppd_iso(tdb=air, tr=radiant, vr=air_speed, rh=rh, met=met, clo=clo,
                             limit_inputs=False, round_output=False).pmv)


def comfort(air, outside, rh, clo, met=1.2, air_speed=0.1, glass=.2):
    """PMV for a driver, with 30% of the surroundings being window glass. rh is 0-1."""
    radiant = 0.7 * air + 0.3 * glass_temperature(outside, air, glass)
    return pmv(air, radiant, air_speed, 100 * rh, met, clo)
