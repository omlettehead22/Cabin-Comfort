import pytest
from cabin.heaters import electricity, heat_per_unit
from cabin.recirculation import Cabin, drive, settled


def test_heat_pump_by_hand():
    assert heat_per_unit("heat pump", 0) == pytest.approx((1.53 + 3.33) / 2)
    assert heat_per_unit("heat pump", -30) == 1 and heat_per_unit("heat pump", 12) == heat_per_unit("heat pump", 0)
    assert electricity(1000, "electric", -7) == 1000
    assert electricity(1595, "heat pump", -7) == pytest.approx(1000)


def test_unknown_heater_is_refused():
    with pytest.raises(ValueError, match="Unknown heater"):
        heat_per_unit("gas", 0)


def test_each_extra_person_saves_75_w():
    one, three = settled(Cabin(), 0, 0, 1)["heat"], settled(Cabin(), 0, 0, 3)["heat"]
    assert one == pytest.approx(75 * 22) and one - three == pytest.approx(150)
    long = drive(Cabin(), 0, 0, people=3, minutes=600)
    assert long["heat"][-1] == pytest.approx(three, rel=.01)


def test_heat_never_goes_negative():
    assert settled(Cabin(), 21, .9, 4)["heat"] == 0
