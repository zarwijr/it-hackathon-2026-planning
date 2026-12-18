"""Fast regression tests (qualifier). Run: python run.py test"""
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from submission.validator import validate  # noqa: E402

SQ = [[0, 0], [100, 0], [100, 100], [0, 100]]
IN = {"L": 1000, "W": 500, "pieces": [
    {"id": "S", "quantity": 1, "vertices": SQ},
    {"id": "C", "quantity": 1, "radius": 30}]}


def sq(dx, dy=0, pts=SQ):
    return [[x + dx, y + dy] for x, y in pts]


def out(*pl):
    return {"placements": list(pl)}


def pl(sid, pid, **kw):
    return dict(set_id=sid, piece_id=pid, **kw)


class Validator(unittest.TestCase):
    def ok(self, o, inp=IN):
        r = validate(inp, o)
        self.assertTrue(r["valid"], r["errors"])
        return r

    def bad(self, o, inp=IN):
        r = validate(inp, o)
        self.assertFalse(r["valid"])
        self.assertEqual(r["n"], 0)
        self.assertEqual(r["WA"], inp["L"] * inp["W"])
        return r

    def test_empty_valid(self):
        self.assertEqual(self.ok(out())["n"], 0)

    def test_boundary_touch_ok(self):
        self.ok(out(pl(1, "S", vertices=sq(0)), pl(1, "C", center=[1000 - 30, 30])))

    def test_outside(self):
        self.bad(out(pl(1, "S", vertices=sq(-0.001)), pl(1, "C", center=[500, 250])))

    def test_polygon_gap_exact(self):
        c1, c2 = pl(1, "C", center=[900, 250]), pl(2, "C", center=[900, 400])
        self.ok(out(pl(1, "S", vertices=sq(0)), c1, pl(2, "S", vertices=sq(101)), c2))
        self.bad(out(pl(1, "S", vertices=sq(0)), c1, pl(2, "S", vertices=sq(100.999)), c2))

    def test_tolerance_1e6(self):
        c1, c2 = pl(1, "C", center=[900, 250]), pl(2, "C", center=[900, 400])
        self.ok(out(pl(1, "S", vertices=sq(0)), c1, pl(2, "S", vertices=sq(101 - 5e-7)), c2))
        self.bad(out(pl(1, "S", vertices=sq(0)), c1, pl(2, "S", vertices=sq(101 - 5e-6)), c2))

    def test_circle_polygon_and_circle_circle_gap(self):
        s = pl(1, "S", vertices=sq(0))
        self.ok(out(s, pl(1, "C", center=[131, 50])))
        self.bad(out(s, pl(1, "C", center=[130.9, 50])))
        two = {"L": 1000, "W": 500, "pieces": [{"id": "C", "quantity": 2, "radius": 30}]}
        self.ok(out(pl(1, "C", center=[30, 30]), pl(1, "C", center=[91, 30])), two)
        self.bad(out(pl(1, "C", center=[30, 30]), pl(1, "C", center=[90.999, 30])), two)

    def test_rotation_ok_flip_bad(self):
        tri = [[0, 0], [100, 0], [20, 50]]
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "T", "quantity": 1, "vertices": tri}]}
        a = math.radians(37)
        rot = [[200 + x * math.cos(a) - y * math.sin(a), 200 + x * math.sin(a) + y * math.cos(a)]
               for x, y in tri]
        self.ok(out(pl(1, "T", vertices=rot)), inp)
        self.bad(out(pl(1, "T", vertices=[[200 - x, 200 + y] for x, y in tri])), inp)

    def test_missing_extra_pieces(self):
        self.bad(out(pl(1, "S", vertices=sq(0))))
        self.bad(out(pl(1, "S", vertices=sq(0)), pl(1, "S", vertices=sq(200)),
                     pl(1, "C", center=[500, 250])))
        self.bad(out(pl(1, "S", vertices=sq(0)), pl(1, "C", center=[500, 250]),
                     pl(2, "C", center=[700, 250])))

    def test_malformed(self):
        self.bad({})
        self.bad(out(pl(1, "S", vertices=SQ[:3]), pl(1, "C", center=[500, 250])))
        self.bad(out(pl(1, "X", vertices=SQ)))


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.inp = os.path.join(self.tmp.name, "in.json")
        with open(self.inp, "w") as f:
            json.dump({"L": 400, "W": 200, "pieces": [
                {"id": "S", "quantity": 1, "vertices": SQ},
                {"id": "C", "quantity": 1, "radius": 30}]}, f)

    def tearDown(self):
        self.tmp.cleanup()

    def run_py(self, *a):
        return subprocess.run([sys.executable, os.path.join(ROOT, "run.py"), *a],
                              capture_output=True, text=True, cwd=self.tmp.name)

    def test_baseline_and_solver_valid_from_other_cwd(self):
        base = os.path.join(self.tmp.name, "base.json")
        subprocess.run([sys.executable, os.path.join(ROOT, "evaluation", "baseline.py"),
                        self.inp, base], check=True)
        sol = os.path.join(self.tmp.name, "solve.json")
        p = self.run_py("solve", self.inp, sol, "--time", "12", "--workers", "2")
        self.assertEqual(p.returncode, 0, p.stderr)
        for o in (base, sol):
            c = self.run_py("check", self.inp, o)
            self.assertEqual(c.returncode, 0, c.stdout)
            self.assertGreater(json.loads(c.stdout)["n"], 0)

    def test_check_nonzero_on_invalid(self):
        o = os.path.join(self.tmp.name, "bad.json")
        with open(o, "w") as f:
            json.dump(out(pl(1, "S", vertices=sq(0))), f)
        self.assertEqual(self.run_py("check", self.inp, o).returncode, 1)
        self.assertEqual(self.run_py("check", self.inp, o + ".missing").returncode, 1)

    def test_render_headless(self):
        o = os.path.join(self.tmp.name, "o.json")
        with open(o, "w") as f:
            json.dump(out(pl(1, "S", vertices=sq(0)), pl(1, "C", center=[200, 100])), f)
        png = os.path.join(self.tmp.name, "o.png")
        p = self.run_py("render", self.inp, o, png)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertGreater(os.path.getsize(png), 1000)


if __name__ == "__main__":
    unittest.main()
