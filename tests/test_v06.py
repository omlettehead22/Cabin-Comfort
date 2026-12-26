import pytest
from cabin.comfort import comfort, pmv
from cabin.range import miles
from cabin.recirculation import Cabin, drive


@pytest.mark.parametrize("air,radiant,speed,rh,met,clo,expected", [
    (22, 22, 0.10, 60, 1.2, 0.5, -0.75), (27, 27, 0.10, 60, 1.2, 0.5, 0.77),
    (27, 27, 0.30, 60, 1.2, 0.5, 0.44), (23.5, 25.5, 0.10, 60, 1.2, 0.5, -0.01)])
def test_pmv_matches_iso_7730_table(air, radiant, speed, rh, met, clo, expected):
    assert pmv(air, radiant, speed, rh, met, clo) == pytest.approx(expected, abs=0.1)


def test_cold_glass_makes_the_same_air_feel_colder():
    assert comfort(22, -10, 0.4, clo=1.0) < comfort(22, 10, 0.4, clo=1.0)


def test_range_by_hand():
    # 150 Wh/mile plus 1500 W at 20 mph (75 Wh/mile) from 18 kWh.
    assert miles(18000, 150, 1500, 20) == pytest.approx(80)


def test_warm_start_needs_less_heat():
    assert drive(Cabin(), 0, 0, start=15)["energy"] < drive(Cabin(), 0, 0)["energy"]
