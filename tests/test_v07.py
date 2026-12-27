import json
import re
import shutil
import subprocess
from pathlib import Path
import numpy as np
import pytest
from cabin.comfort import comfort
from cabin.cooling import Summer, load
from cabin.range import miles
from cabin.recirculation import Cabin, saturation, settled, share_for_co2

PAGE = Path(__file__).parent.parent / "calculator" / "index.html"
ROADS = {"city": (155.55576836979498, 19.516443233695348), "open": (185.4147735491256, 48.248421445404546)}
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")


def page(cases):
    code = re.search(r'<script id="model">(.*?)</script>', PAGE.read_text(), re.S).group(1)
    code += "\nconst c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(s=>run(s))))"
    out = subprocess.run(["node", "-e", code], input=json.dumps(cases), capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def python(s):
    c, n, r = Cabin(), s["people"], s["recirc"]
    a = settled(c, s["out"], r, n, s["set"])
    if s["summer"]:
        q = load(c, Summer(s["out"], s["rh"], s["sun"]), r, n, inside=s["set"])
        power, rh, clo = max(q["total"], 0) / 2.9, 0.5, 0.5
    else:
        power, rh, clo = a["heat"], min(a["water"] / saturation(s["set"]), 1), 1.0
    wh, mph = ROADS[s["road"]]
    return dict(power=power, co2=a["co2"], miles=miles(18500, wh, power, mph), fog=a["fog_margin"],
                pmv=comfort(s["set"], s["out"], rh, clo))


def test_page_matches_python_on_600_random_settings():  # G1
    g = np.random.default_rng(7)
    cases = []
    for i in range(600):
        hot = bool(i % 2)
        cases.append(dict(summer=hot, out=float(g.uniform(18, 45) if hot else g.uniform(-20, 15)),
                          set=float(g.uniform(16, 27)), rh=float(g.uniform(.1, .95)), sun=float(g.uniform(0, 1000)),
                          people=int(g.integers(1, 5)), recirc=float(g.uniform(0, .95)), road=["city", "open"][i % 3 % 2]))
    for s, got in zip(cases, page(cases)):
        want = python(s)
        for k in ("power", "co2", "miles"):
            assert got[k] == pytest.approx(want[k], rel=5e-3, abs=1e-6), (k, s)
        assert got["pmv"] == pytest.approx(want["pmv"], abs=0.01), s
        if not s["summer"]:
            assert got["fog"] == pytest.approx(want["fog"], abs=0.02), s


def test_page_reproduces_the_readme_table():  # G2
    r = share_for_co2(Cabin(), 1)
    base = dict(set=22, rh=.45, sun=850, people=1)
    cases = [dict(base, summer=False, out=0, recirc=q, road=road) for q in (0, r) for road in ("city", "open")]
    cases += [dict(base, summer=True, out=35, set=22.2, recirc=q, road=road) for q in (0, r) for road in ("city", "open")]
    assert [round(x["miles"]) for x in page(cases)] == [77, 84, 89, 89, 91, 91, 99, 93]


def test_page_heat_pump_matches_python():  # v0.8.2
    from cabin.heaters import electricity
    for out in (-25, -18, -12, -8.5, -7, -3, 0, 9):
        s = dict(summer=False, out=out, set=22, rh=.5, sun=0, people=1, recirc=.4, road="city")
        heat = settled(Cabin(), out, .4)["heat"]
        got = page([s, dict(s, heater="pump")])
        assert got[0]["power"] == pytest.approx(heat) and got[1]["power"] == pytest.approx(electricity(heat, "heat pump", out))
