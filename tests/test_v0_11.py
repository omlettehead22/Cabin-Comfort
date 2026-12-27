from cabin.current import LEAK, fresh_flow, run
import pytest


def test_full_recirculation_saves_what_two_real_vehicles_saved():
    a, b = run(0)["power"], run(0, recirculated=1)["power"]
    assert 1 - b / a == pytest.approx(((1 - 2470 / 3311) + .275) / 2, abs=.005)


def test_the_correction_changes_heat_but_not_air():
    r = run(0, recirculated=.5)
    assert r["co2"] == pytest.approx(420 + 18.75 / 3600 / (.5 * fresh_flow(0)) * 1e6, rel=1e-3)
