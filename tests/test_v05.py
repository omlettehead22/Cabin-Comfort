import pytest
from cabin.cooling import Summer, load, humidity
from cabin.recirculation import Cabin


def test_load_by_hand_with_dry_air():
    # Outside air no wetter than the cabin: no moisture load except the person's.
    s = Summer(outside=32, rh=0.2, sun=500)
    q = load(Cabin(), s, 0.0, inside=22, aperture=1.0)
    assert q["walls"] == pytest.approx(36 * 10)
    assert q["fresh"] == pytest.approx(39 * 10)
    assert q["sun"] == 500 and q["people"] == pytest.approx(75)
    assert q["total"] == pytest.approx(sum(q[k] for k in ("walls", "fresh", "moisture", "sun", "people")))


def test_humid_air_adds_moisture_load():
    dry = load(Cabin(), Summer(32, .2, 500), 0.0)
    wet = load(Cabin(), Summer(32, .75, 500), 0.0)
    assert dry["moisture"] < 50 < 300 < wet["moisture"]


def test_recirculation_cuts_only_the_fresh_air_parts():
    a, b = (load(Cabin(), Summer(35, .45, 850), r) for r in (0, .5))
    assert b["fresh"] == pytest.approx(a["fresh"] / 2)
    assert b["walls"] == a["walls"] and b["sun"] == a["sun"]


def test_recirculation_backfires_when_outside_is_cooler():
    s = Summer(18, .5, 700)
    assert load(Cabin(), s, .7)["total"] > load(Cabin(), s, 0)["total"]


def test_humidity():
    assert humidity(35, .4) == pytest.approx(14.2, abs=0.3)  # g/kg, psychrometric chart
