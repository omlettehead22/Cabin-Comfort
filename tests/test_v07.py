import json
import re
import shutil
import subprocess
from pathlib import Path
import numpy as np
import pytest
from cabin.current import run
from cabin.recirculation import Cabin, settled, share_for_co2

PAGE = Path(__file__).parent.parent / "calculator" / "index.html"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")


def page(cases):
    code = re.search(r'<script id="model">(.*?)</script>', PAGE.read_text(), re.S).group(1)
    code += "\nconst c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(s=>run(s))))"
    out = subprocess.run(["node", "-e", code], input=json.dumps(cases), capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def python(s):
    r = run(s["out"], s["set"], s["summer"], s["recirc"], s["people"], s["road"], "electric", s["rh"], s["sun"])
    fog = None if s["summer"] else settled(Cabin(), s["out"], min(s["recirc"], 1 - 4 * 1.2072 / 39), s["people"], s["set"], glass=.16)["fog_margin"]
    return dict(r, fog=fog)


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
    assert [round(x["miles"]) for x in page(cases)] == [75, 82, 82, 85, 91, 91, 95, 92]


def test_page_heat_pump_matches_python():  # v0.8.2
    for out in (-25, -18, -12, -8.5, -7, -3, 0, 9):
        for road in ("city", "open"):
            s = dict(summer=False, out=out, set=22, rh=.5, sun=0, people=1, recirc=.4, road=road, heater="pump")
            assert page([s])[0]["power"] == pytest.approx(run(out, recirculated=.4, road=road, heater="heat pump")["power"])
