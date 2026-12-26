import os
import numpy as np
import pytest
from cabin.i3 import Trip
from cabin.warmstart import KEYS, steady_interior, start_interior, simulate, sources

I3 = os.environ.get("I3_DATA", "data/i3")
X = np.log([60., 40., 15e3, 100., 100e3, 40.])


def trip(name, start, minutes, air0, coolant0, power=1500.):
    n = int(minutes * 12)
    f = lambda v: np.full(n, float(v))
    return Trip(name, "d", "dark", f(power), f(3), f(40), f(0), f(air0), coolant0,
                np.datetime64(start), whole=True)


def test_steady_interior_lies_between_air_and_outside():
    assert steady_interior(X, 22., 2.) == pytest.approx((100 * 22 + 40 * 2) / 140)


def test_rules_are_chosen_as_written():
    a = trip("a", "2020-01-01T08:00", 30, 4., 3.)
    b = trip("b", "2020-01-01T08:40", 30, 18., 40.)      # 10 min later
    c = trip("c", "2020-01-02T08:00", 30, 19., 50.)      # next day but hot coolant
    s = sources([a, b, c])
    assert s == {"a": ("air", None), "b": ("previous", "a"), "c": ("steady", None)}


def test_back_to_back_trips_match_one_long_trip():
    long = trip("l", "2020-01-01T08:00", 60, 4., 4.)
    T = simulate(X, long, 4.)
    first = trip("f", "2020-01-01T08:00", 30, 4., 4.)
    second = trip("s", "2020-01-01T08:30", 30, T[360, 1], T[360, 0])
    got = start_interior(X, "s", {"f": first, "s": second}, sources([first, second]))
    assert got == pytest.approx(T[360, 3], abs=0.2)


def test_interior_cools_while_parked():
    first = trip("f", "2020-01-01T08:00", 30, 4., 4.)
    ends = []
    for start in ("2020-01-01T08:35", "2020-01-01T10:30"):
        s = trip("s", start, 30, 15., 30.)
        ends.append(start_interior(X, "s", {"f": first, "s": s}, sources([first, s])))
    assert ends[0] > ends[1] > 3


@pytest.mark.skipif(not os.path.isdir(I3), reason="dataset not downloaded")
def test_real_trips_get_the_expected_rule():
    from cabin.i3 import load_winter
    s = sources(load_winter(I3).values())
    assert s["B16"] == ("previous", "B15") and s["B28"] == ("previous", "B27")
    assert s["B09"][0] == "steady" and s["B05"][0] == "air"
