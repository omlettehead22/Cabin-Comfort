import os
import numpy as np
import pytest
from cabin.model import simulate, fit_tau, fit_exponential

DATA = os.environ.get("CABIN_DATA", "data/Thermal Cabin Database.xlsx")


def test_constant_outside_matches_exact_solution():
    T = simulate(50.0, np.full(11, 20.0), dt=60, tau=600)
    assert T[-1] == pytest.approx(20 + 30 * np.exp(-1))


def test_fit_tau_recovers_known_value():
    out = 25 + 3 * np.sin(np.linspace(0, 3, 400))
    T = simulate(45.0, out, dt=14, tau=3600)
    assert fit_tau(T, out, dt=14) == pytest.approx(3600, rel=1e-3)


def test_fit_exponential_recovers_known_values():
    t = np.arange(100) * 13.0
    T = 40 - 15 * np.exp(-t / 500)
    tau, end = fit_exponential(T, dt=13)
    assert tau == pytest.approx(500, rel=1e-3)
    assert end == pytest.approx(40, abs=1e-3)


@pytest.mark.skipif(not os.path.exists(DATA), reason="dataset not downloaded")
def test_columns_are_aligned_for_every_run():
    from cabin.data import load
    runs = load(DATA)
    assert len(runs) == 7
    for df in runs.values():
        five = df[["windshield", "lsw", "rsw", "console", "rear"]].median(axis=1)
        np.testing.assert_allclose(df["median"], five)
