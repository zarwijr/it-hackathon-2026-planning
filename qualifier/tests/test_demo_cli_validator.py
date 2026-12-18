"""Focused tests: docs/build_demo.py, run.py CLI, validator edge cases (rotations, circles, incomplete sets).
Offline, stdlib + project deps only."""
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from submission.validator import validate  # noqa: E402

BUILD = os.path.join(ROOT, "docs", "build_demo.py")
RUN = os.path.join(ROOT, "run.py")
SQ = [[0, 0], [100, 0], [100, 100], [0, 100]]
TRI = [[0, 0], [100, 0], [20, 50]]
INP = {"L": 1000, "W": 500, "pieces": [
    {"id": "S", "quantity": 2, "vertices": SQ},
    {"id": "C", "quantity": 1, "radius": 30}]}


def jwrite(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj), encoding="utf-8")


def jread(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def pl(sid, pid, **kw):
    return dict(set_id=sid, piece_id=pid, **kw)


def shift(pts, dx, dy=0):
    return [[x + dx, y + dy] for x, y in pts]


def rot(pts, deg, dx, dy):
    a = math.radians(deg)
    return [[dx + x * math.cos(a) - y * math.sin(a), dy + x * math.sin(a) + y * math.cos(a)]
            for x, y in pts]


def full_set(sid, x0):
    return [pl(sid, "S", vertices=shift(SQ, x0)), pl(sid, "S", vertices=shift(SQ, x0 + 101)),
            pl(sid, "C", center=[x0 + 250, 250])]


class ValidatorEdges(unittest.TestCase):
    def check(self, out, inp=INP, valid=True):
        r = validate(inp, {"placements": out})
        self.assertEqual(r["valid"], valid, r["errors"])
        if not valid:
            self.assertEqual(r["n"], 0)
            self.assertEqual(r["WA"], inp["L"] * inp["W"])
        return r

    def test_two_complete_sets_counted(self):
        r = self.check(full_set(1, 0) + full_set(7, 400))
        self.assertEqual(r["n"], 2)

    def test_incomplete_set_invalidates_everything(self):
        self.check(full_set(1, 0) + full_set(2, 400)[:-1], valid=False)   # missing circle
        self.check(full_set(1, 0) + full_set(2, 400)[1:], valid=False)    # one square short

    def test_extra_piece_in_set(self):
        self.check(full_set(1, 0) + [pl(1, "C", center=[900, 400])], valid=False)

    def test_rotated_polygon_any_angle(self):
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "T", "quantity": 1, "vertices": TRI}]}
        for deg in (0, 1e-3, 45, 90, 179.9, 270, -33):
            self.check([pl(1, "T", vertices=rot(TRI, deg, 300, 250))], inp)

    def test_rotation_beyond_tolerance_or_mirror_rejected(self):
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "T", "quantity": 1, "vertices": TRI}]}
        bent = rot(TRI, 30, 300, 250)
        bent[2][0] += 1e-4
        self.check([pl(1, "T", vertices=bent)], inp, valid=False)
        self.check([pl(1, "T", vertices=[[300 + x, 250 - y] for x, y in TRI])], inp, valid=False)
        self.check([pl(1, "T", vertices=list(reversed(rot(TRI, 30, 300, 250))))], inp, valid=False)

    def test_rotated_piece_out_of_cloth(self):
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "T", "quantity": 1, "vertices": TRI}]}
        self.check([pl(1, "T", vertices=rot(TRI, 90, 20, 50))], inp, valid=False)  # x min = 20 - 50 = -30
        self.check([pl(1, "T", vertices=rot(TRI, 90, 120, 50))], inp)

    def test_circle_boundaries(self):
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "C", "quantity": 1, "radius": 30}]}
        self.check([pl(1, "C", center=[30, 30])], inp)
        self.check([pl(1, "C", center=[970, 470])], inp)
        self.check([pl(1, "C", center=[29.99, 30])], inp, valid=False)
        self.check([pl(1, "C", center=[970.01, 470])], inp, valid=False)
        self.check([pl(1, "C", center=[30, 470.01])], inp, valid=False)

    def test_circle_circle_and_circle_polygon_gap(self):
        two = {"L": 1000, "W": 500, "pieces": [{"id": "C", "quantity": 2, "radius": 30}]}
        self.check([pl(1, "C", center=[30, 30]), pl(1, "C", center=[91, 30])], two)
        self.check([pl(1, "C", center=[30, 30]), pl(1, "C", center=[90.5, 30])], two, valid=False)
        sq = [pl(1, "S", vertices=SQ), pl(1, "S", vertices=shift(SQ, 300))]
        self.check(sq + [pl(1, "C", center=[131, 50])])
        self.check(sq + [pl(1, "C", center=[130.5, 50])], valid=False)
        self.check(sq + [pl(1, "C", center=[50, 50])], valid=False)  # nested/overlap

    def test_circle_diagonal_corner_gap(self):
        # nearest point is the square's corner (100,100): distance from (x,y) minus r
        d = 31 / math.sqrt(2)
        sq = [pl(1, "S", vertices=SQ), pl(1, "S", vertices=shift(SQ, 400))]
        self.check(sq + [pl(1, "C", center=[100 + d + 1e-9, 100 + d + 1e-9])])
        self.check(sq + [pl(1, "C", center=[100 + d - 0.01, 100 + d - 0.01])], valid=False)

    def test_malformed_values(self):
        self.check([pl(1, "C", center=["a", 1])] + full_set(2, 400)[:2], valid=False)
        self.check([pl(1, "C", center=[float("nan"), 100])], valid=False)
        self.check([pl(1, "C", center=[100])], valid=False)
        self.check([pl(1, ["S"], vertices=SQ)], valid=False)           # unhashable id
        self.check([pl("1", "S", vertices=SQ)], valid=False)           # str set id
        self.check([pl(True, "S", vertices=SQ)], valid=False)          # bool set id
        self.check([pl(1, "S", vertices=[[0, 0], [1, "x"], [2, 2], [3, 3]])], valid=False)
        self.check(["junk"], valid=False)
        self.assertFalse(validate(INP, {"placements": "no"})["valid"])
        self.assertFalse(validate(INP, [])["valid"])

    def test_empty_placements_valid_n0(self):
        r = self.check([])
        self.assertEqual(r["n"], 0)


class CliAndDemo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.inp = self.path("in.json")
        self.out = self.path("out.json")
        jwrite(self.inp, INP)
        jwrite(self.out, {"placements": full_set(1, 0) + full_set(2, 400)})

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, n):
        return os.path.join(self.d, n)

    def py(self, *a):
        return subprocess.run([sys.executable, *a], capture_output=True, text=True, cwd=self.d)

    def test_check_valid_and_json_output(self):
        p = self.py(RUN, "check", self.inp, self.out)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(json.loads(p.stdout)["n"], 2)

    def test_check_invalid_missing_bad_json_and_usage(self):
        bad = self.path("bad.json")
        jwrite(bad, {"placements": full_set(1, 0)[:-1]})
        self.assertEqual(self.py(RUN, "check", self.inp, bad).returncode, 1)
        self.assertEqual(self.py(RUN, "check", self.inp, self.path("nope.json")).returncode, 1)
        pathlib.Path(bad).write_text("{not json", encoding="utf-8")
        self.assertEqual(self.py(RUN, "check", self.inp, bad).returncode, 1)
        self.assertEqual(self.py(RUN, "check", self.inp).returncode, 2)
        self.assertEqual(self.py(RUN).returncode, 2)
        self.assertEqual(self.py(RUN, "bogus").returncode, 2)

    def build(self, html=None, *extra):
        html = html or self.path("demo.html")
        p = self.py(BUILD, self.inp, self.out, "-o", html, *extra)
        self.assertEqual(p.returncode, 0, p.stderr)
        return html, p.stderr

    def embedded(self, html):
        m = re.search(r"var DEFAULT=(\{.*?\});\nvar NS", pathlib.Path(html).read_text(encoding="utf-8"), re.S)
        self.assertIsNotNone(m)
        return json.loads(m.group(1))

    def test_demo_offline_and_self_contained(self):
        html, err = self.build()
        txt = pathlib.Path(html).read_text(encoding="utf-8")
        self.assertNotIn("__DATA__", txt)
        self.assertNotIn("__LABEL__", txt)
        self.assertIsNone(re.search(r"""(src|href)\s*=\s*["']?(https?:)?//""", txt))
        self.assertIsNone(re.search(r"\b(fetch|XMLHttpRequest|WebSocket|sendBeacon)\b", txt))
        self.assertEqual(txt.count("<script"), 1)
        self.assertIn("sets=2", err)
        self.assertIn("util=", err)

    def test_demo_embedded_data_complete_with_circle_radius(self):
        html, _ = self.build()
        d = self.embedded(html)
        self.assertEqual((d["L"], d["W"]), (1000, 500))
        self.assertEqual(len(d["pl"]), 6)
        circles = [q for q in d["pl"] if "c" in q]
        self.assertEqual(len(circles), 2)
        self.assertTrue(all(q["r"] == 30 for q in circles))   # radius comes from the input
        piece = {p["id"]: p for p in d["pieces"]}
        self.assertAlmostEqual(piece["C"]["a"], math.pi * 900, places=2)
        self.assertEqual(piece["S"]["a"], 10000)

    def test_demo_escapes_script_breakout(self):
        inp = dict(INP, pieces=[dict(p) for p in INP["pieces"]])
        inp["pieces"][0]["id"] = "S</script><b>"
        out = {"placements": [pl(1, "S</script><b>", vertices=SQ)]}
        jwrite(self.inp, inp)
        jwrite(self.out, out)
        html, _ = self.build()
        txt = pathlib.Path(html).read_text(encoding="utf-8")
        self.assertEqual(txt.count("</script>"), 1)

    def test_demo_decimals_option(self):
        out = {"placements": [pl(1, "C", center=[30.123456, 30.987654])]}
        jwrite(self.out, out)
        d = self.embedded(self.build(None, "--decimals", "3")[0])
        self.assertEqual(d["pl"][0]["c"], [30.123, 30.988])

    def test_demo_missing_input_fails_cleanly(self):
        p = self.py(BUILD, self.path("missing.json"), self.out, "-o", self.path("x.html"))
        self.assertNotEqual(p.returncode, 0)
        self.assertFalse(os.path.exists(self.path("x.html")))

    def test_default_demo_matches_real_pair_if_present(self):
        demo = os.path.join(ROOT, "docs", "demo.html")
        inp = os.path.join(os.path.dirname(ROOT), "data", "train", "set_000003.json")
        out = os.path.join(ROOT, "out", "set_000003.json")
        if not (os.path.isfile(inp) and os.path.isfile(out)):
            # same fallback as docs/build_demo.py: bundled examples/ pair
            inp = os.path.join(ROOT, "examples", "set_000003.input.json")
            out = os.path.join(ROOT, "examples", "set_000003.output.json")
        if not all(os.path.exists(f) for f in (demo, inp, out)):
            self.skipTest("default demo inputs not present")
        d = self.embedded(demo)
        r = validate(jread(inp), jread(out))
        self.assertTrue(r["valid"], r["errors"])
        self.assertEqual(len({q["s"] for q in d["pl"]}), r["n"])


if __name__ == "__main__":
    unittest.main()
