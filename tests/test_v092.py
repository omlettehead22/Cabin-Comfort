import pytest
from cabin.current import cold_start_miles, run
from cabin.warmup import LOSS, drive


def test_winter_by_hand():
    assert run(0)["power"] == pytest.approx(80 * 22)
    assert run(0, road="open")["power"] == pytest.approx(92 * 22)
    assert run(0, recirculated=.5)["heat"] == pytest.approx((41 + 39 * (1 - .62 * .5)) * 22)
    assert run(0, people=3)["heat"] == pytest.approx(80 * 22 - 150)


def test_summer_saving_is_046_of_the_old_model():
    from cabin.cooling import Summer, load
    from cabin.recirculation import Cabin
    a, b = (load(Cabin(), Summer(35, .45, 850), q, inside=22)["total"] / 2.9 for q in (0, .7))
    hot = [run(35, summer=True, recirculated=q, rh=.45, sun=850)["power"] for q in (0, .7)]
    assert hot[0] == pytest.approx(a) and hot[0] - hot[1] == pytest.approx(.46 * (a - b))


def test_cold_start_costs_miles_only_when_cold():
    lo, hi = cold_start_miles(0)
    assert 0 < lo < hi < 5 and cold_start_miles(22) == (0, 0)


def test_thermostat_settles_at_the_steady_heat():
    r = drive((150, 60, 20, 150), 0, 1500)
    assert r["air"][-1] == pytest.approx(22, abs=.1) and r["heat"][-1] == pytest.approx(LOSS * 22, rel=.02)


def test_a_car_is_never_sealed():  # v0.9.3
    from cabin.current import LEAK, fresh_flow
    assert fresh_flow(1) == LEAK and fresh_flow(0) == pytest.approx(39 / 1.2072)
    assert run(0, recirculated=1)["heat"] == pytest.approx((41 + 39 * (1 - .62 * (1 - LEAK / fresh_flow(0)))) * 22)
    assert run(0, recirculated=1)["co2"] == pytest.approx(420 + 18.75 / 3600 / LEAK * 1e6, rel=1e-3)
