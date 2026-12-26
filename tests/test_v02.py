import os
import numpy as np
import pytest
from cabin.multipart import simulate_parts, sun_estimate, NAMES, AIR

I3 = os.environ.get("I3_DATA", "data/i3")
P = dict(heater_ua=60., vent_ua=80., int_ua=50., int_c=60e3, cool_c=15e3,
         shell_ua=20., shell_c=50e3, out_ua=20., out_v=0.5, sun_a=0.)


def run(minutes=20, power=2000., out=5., t0=(5., 5., 5., 5.), dt=5., p=P, v=50.):
    n = int(minutes * 60 / dt) + 1
    return simulate_parts(np.array(t0), np.full(n, power), np.full(n, out),
                          np.full(n, v), np.zeros(n), dt, [p[k] for k in NAMES])


def test_no_heat_and_equal_temperatures_stay_put():
    np.testing.assert_allclose(run(power=0.), 5., atol=1e-9)


def test_steady_state_matches_hand_calculation():
    # All heat must leave by ventilation plus the path through the shell.
    T = run(minutes=3000)
    shell_path = 1 / (1 / 20 + 1 / (20 + 0.5 * 50))
    assert T[-1, AIR] == pytest.approx(5 + 2000 / (80 + shell_path), abs=1e-3)


def test_energy_is_conserved():
    # Sealed, unheated-from-outside cabin: stored heat must equal heat supplied.
    p = dict(P, vent_ua=0., out_ua=0., out_v=0.)
    T = run(minutes=20, p=p)
    caps = np.array([15e3, 3.6e3, 60e3, 50e3])
    assert ((T[-1] - T[0]) * caps).sum() == pytest.approx(2000 * 1200, rel=1e-6)


def test_five_second_step_is_fine_enough():
    # Compare after the first minute.
    a, b = run(dt=5.), run(dt=0.5)[::10]
    assert np.abs(a - b)[12:, AIR].max() < 0.2


def test_sun_estimate():
    assert sun_estimate("2020-01-09 23:00", "sunny", np.array([0.]))[0] == 0
    noon = sun_estimate("2020-01-09 12:15", "sunny", np.array([0.]))[0]
    assert 150 < noon < 400
    assert sun_estimate("2020-01-09 12:15", "cloudy", np.array([0.]))[0] < noon


@pytest.mark.skipif(not os.path.isdir(I3), reason="dataset not downloaded")
def test_trip_selection_matches_the_written_test():
    from cabin.i3 import load_winter, HELD_OUT
    trips = load_winter(I3)
    assert len(trips) == 36
    assert "B02" not in trips and "B38" not in trips
    assert set(HELD_OUT) <= set(trips) and len(HELD_OUT) == 11
    held_days = {trips[k].day for k in HELD_OUT}
    assert not held_days & {t.day for k, t in trips.items() if k not in HELD_OUT}
    for t in trips.values():
        assert np.isfinite(t.air).all() and t.power.max() < 8000
