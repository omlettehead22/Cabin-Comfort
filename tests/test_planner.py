"""The planner never recommends breaking a limit, never leaves range behind, and its page gives the same answers."""
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
import numpy as np
import pytest
from cabin.current import LEAK, fresh_flow, run
from cabin.planner import CABIN_AIR, FOG_SAFETY, MOST, peak, plan
from cabin.recirculation import Cabin, CO2_PERSON, settled

ROOT = Path(__file__).parent.parent


def cases(n=500, seed=11):
    g = np.random.default_rng(seed)
    return [dict(outside=float(g.uniform(-20, 45)), inside=float(g.uniform(16, 27)), people=int(g.integers(1, 5)),
                 road=str(g.choice(["city", "open"])), heater=str(g.choice(["electric", "heat pump"])),
                 limit=int(g.choice([1000, 1500])), rh=float(g.uniform(.1, .95)), sun=float(g.uniform(0, 1000))) for _ in range(n)]


def limits(c, share):
    """CO2 and fog margin worked out by the older model code, not by the planner."""
    a = settled(Cabin(), c["outside"], share, c["people"], c["inside"], glass=.16)
    return a["co2"], math.inf if c["outside"] > c["inside"] else a["fog_margin"]


def test_recommendation_keeps_both_limits_and_is_the_most_allowed():
    seen = set()
    for c in cases():
        p = plan(**c)
        co2, fog = limits(c, p["share"])
        seen.add(p["stop"])
        if p["stop"] == "no gain":
            assert p["share"] == 0 and p["minutes"] == 0 and p["enough"], c
        elif p["enough"]:
            assert co2 <= c["limit"] + .01 and fog >= FOG_SAFETY - 1e-6, c
            if p["share"] < MOST - 1e-9:
                co2, fog = limits(c, p["share"] + .005)
                assert co2 > c["limit"] or fog < FOG_SAFETY, c
        else:
            assert p["share"] == 0 and (co2 > c["limit"] or fog < FOG_SAFETY), c
    assert {"co2", "fog", "no gain"} <= seen


def test_button_timing_keeps_both_limits_when_stepped_second_by_second():
    for c in cases(60, 3):
        p = plan(**c)
        if not p["minutes"]:
            continue
        level, top = 0.0, 0.0  # CO2 above outside, as a fraction
        for t in range(3 * 3600):
            flow = LEAK if t % 600 < 60 * p["minutes"] else fresh_flow(0)
            level += (c["people"] * CO2_PERSON - flow * level) / CABIN_AIR
            if t > 2 * 3600:
                top = max(top, level)
        button = next(o for o in p["options"] if o["name"] == "button")
        assert 420 + top * 1e6 == pytest.approx(button["co2"], rel=.01), c
        assert button["co2"] <= c["limit"] + .01
        if button["fog"] is not None:
            assert button["fog"] >= FOG_SAFETY - 1e-6


def test_always_on_or_off_is_the_steady_answer():
    assert peak(0, 1) == pytest.approx(1 / fresh_flow(0))
    assert peak(10, 1) == pytest.approx(1 / LEAK)


def test_fast_switching_nearly_reaches_the_steady_blend():
    """One driver at 5 C, where CO2 sets the limit: switched every minute, the button averages within 2 points of the steady answer."""
    on = max(i / 1000 for i in range(1000) if peak(i / 1000, CO2_PERSON, cycle=1) * 1e6 + 420 <= 1000)
    average = on * (1 - LEAK / fresh_flow(0))
    assert plan(5.0)["share"] - .02 <= average <= plan(5.0)["share"]


def test_plan_beats_the_button_which_beats_doing_nothing():
    for c in cases():
        p = plan(**c)
        m = {o["name"]: o["miles"] for o in p["options"]}
        assert m["none"] <= m["button"] + 1e-9 and m["button"] <= m["plan"] + 1e-9, c
        if p["share"]:
            assert m["plan"] >= m["none"] + .1, c


def page(name):
    return (ROOT / name / "index.html").read_text()


def script(html, name):
    return re.search(rf'<script id="{name}">(.*?)</script>', html, re.S).group(1)


def test_planner_page_uses_the_calculators_model_unchanged():
    assert script(page("planner"), "model") == script(page("calculator"), "model")


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
def test_page_matches_python_on_500_random_settings():
    html = page("planner")
    code = script(html, "model") + script(html, "plan")
    code += "\nconst c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(plan)))"
    every = cases()
    asked = [dict(out=c["outside"], set=c["inside"], people=c["people"], road=c["road"], limit=c["limit"], rh=c["rh"],
                  sun=c["sun"], heater="pump" if c["heater"] == "heat pump" else "electric") for c in every]
    out = subprocess.run(["node", "-e", code], input=json.dumps(asked), capture_output=True, text=True, check=True)
    for c, got in zip(every, json.loads(out.stdout)):
        want = plan(**c)
        assert (got["stop"], got["minutes"], got["enough"]) == (want["stop"], want["minutes"], want["enough"]), c
        assert got["share"] == pytest.approx(want["share"], abs=.002), c
        assert [o["name"] for o in got["options"]] == [o["name"] for o in want["options"]]
        for a, b in zip(got["options"], want["options"]):
            assert a["miles"] == pytest.approx(b["miles"], rel=5e-3), (c, a["name"])
            assert a["co2"] == pytest.approx(b["co2"], rel=5e-3), (c, a["name"])
            assert (a["fog"] is None) == (b["fog"] is None)
            if b["fog"] is not None:
                assert a["fog"] == pytest.approx(b["fog"], abs=.05), (c, a["name"])
