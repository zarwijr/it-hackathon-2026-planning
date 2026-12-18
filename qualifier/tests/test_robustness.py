"""Regression tests for the robustness fixes (solver guards, CLI fallback, validator, bench)."""
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(ROOT, "evaluation")
sys.path.insert(0, ROOT)
sys.path.insert(0, EVAL)
from submission import solve as solve_mod  # noqa: E402
from submission.validator import validate  # noqa: E402

SQ = [[0, 0], [100, 0], [100, 100], [0, 100]]
IN = {"L": 1000, "W": 500, "pieces": [
    {"id": "S", "quantity": 1, "vertices": SQ},
    {"id": "C", "quantity": 1, "radius": 30}]}
VALID_OUT = {"placements": [
    {"set_id": 1, "piece_id": "S", "vertices": SQ},
    {"set_id": 1, "piece_id": "C", "center": [500, 250]}]}


def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


class SolverGuards(unittest.TestCase):
    def test_single_worker_exception_falls_back_to_empty(self):
        with mock.patch.object(solve_mod, "run_task", side_effect=RuntimeError("boom")):
            out = solve_mod.solve(IN, time_limit=6.0, workers=1)
        self.assertEqual(out, {"placements": []})

    def test_pool_creation_failure_falls_back_to_single_worker(self):
        import multiprocessing as mp
        with mock.patch.object(mp, "get_context", side_effect=PermissionError("no sem")):
            out = solve_mod.solve(IN, time_limit=6.0, workers=2)
        self.assertTrue(validate(IN, out)["valid"])

    def test_cli_writes_empty_output_when_solver_crashes(self):
        with tempfile.TemporaryDirectory() as d:
            inp, outp = os.path.join(d, "in.json"), os.path.join(d, "out.json")
            write(inp, IN)
            code = ("import sys; sys.path.insert(0, %r); from submission import solve as s; "
                    "s.solve = lambda *a, **k: 1/0; "
                    "sys.argv = ['solve.py', %r, %r, '--time', '5']; s.main()" % (ROOT, inp, outp))
            p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(outp, encoding="utf-8") as f:
                got = json.load(f)
            self.assertEqual(got, {"placements": []})
            self.assertTrue(validate(IN, got)["valid"])


class ValidatorFixes(unittest.TestCase):
    def test_min_gap_none_not_infinity(self):
        inp = {"L": 1000, "W": 500, "pieces": [{"id": "S", "quantity": 1, "vertices": SQ}]}
        r = validate(inp, {"placements": [{"set_id": 1, "piece_id": "S", "vertices": SQ}]})
        self.assertTrue(r["valid"], r["errors"])
        self.assertIsNone(r["min_gap"])
        self.assertNotIn("Infinity", json.dumps(r))
        json.loads(json.dumps(r, allow_nan=False))      # strict JSON

    def test_large_circle_close_polygon_not_missed(self):
        # Disc r=2000; a thin bar 0.5 mm from it, along the direction halfway between two
        # vertices of the buffered 64-gon. The old buffered search polygon was 1.9 mm away
        # (> the 1.01 mm query distance) and missed this pair; the bounding box does not.
        R, a = 2000.0, math.radians(2.8125)
        local = [[R + 0.5, -0.5], [R + 20, -0.5], [R + 20, 0.5], [R + 0.5, 0.5]]
        inp = {"L": 4300, "W": 4300, "pieces": [
            {"id": "C", "quantity": 1, "radius": R},
            {"id": "B", "quantity": 1, "vertices": local}]}
        cx = cy = 2100.0
        ca, sa = math.cos(a), math.sin(a)
        placed = [[cx + x * ca - y * sa, cy + x * sa + y * ca] for x, y in local]
        r = validate(inp, {"placements": [
            {"set_id": 1, "piece_id": "C", "center": [cx, cy]},
            {"set_id": 1, "piece_id": "B", "vertices": placed}]})
        self.assertFalse(r["valid"])
        self.assertTrue(any("distance" in e for e in r["errors"]), r["errors"])


class BenchRobustness(unittest.TestCase):
    def test_compare_rejects_empty_dataset(self):
        import compare
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(compare.main(["--train", d, "--out", os.path.join(d, "o")]), 2)

    def test_run_bench_rejects_empty_dataset(self):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, ITH_TRAIN=d)
            p = subprocess.run([sys.executable, os.path.join(EVAL, "run_bench.py"),
                                os.path.join(ROOT, "evaluation", "baseline.py"),
                                os.path.join(d, "o"), "3"], capture_output=True, text=True, env=env)
            self.assertEqual(p.returncode, 2, p.stderr)
            self.assertNotIn("ZeroDivision", p.stderr)

    def test_pipeline_rejects_empty_dataset(self):
        with tempfile.TemporaryDirectory() as d:
            p = subprocess.run([sys.executable, os.path.join(EVAL, "pipeline.py"), d,
                                "-o", os.path.join(d, "o")], capture_output=True, text=True)
            self.assertEqual(p.returncode, 2, p.stderr)

    def test_pipeline_removes_stale_output(self):
        import pipeline
        with tempfile.TemporaryDirectory() as d:
            inp = os.path.join(d, "set_000001.json")
            write(inp, IN)
            outdir = os.path.join(d, "o")
            os.makedirs(outdir)
            stale = os.path.join(outdir, "set_000001.json")
            write(stale, VALID_OUT)
            row = pipeline.run_one(inp, outdir, 5.0, ["--bogus-flag"])   # solver exits non-zero
            self.assertFalse(os.path.exists(stale))
            self.assertEqual(row[4], False)

    def test_run_bench_removes_stale_output(self):
        with tempfile.TemporaryDirectory() as d:
            train, outdir = os.path.join(d, "train"), os.path.join(d, "o")
            os.makedirs(train)
            os.makedirs(outdir)
            write(os.path.join(train, "set_000001.json"), IN)
            write(os.path.join(outdir, "set_000001.json"), VALID_OUT)     # stale
            crash = os.path.join(d, "crash.py")
            with open(crash, "w") as f:
                f.write("import sys; sys.exit(3)\n")
            env = dict(os.environ, ITH_TRAIN=train)
            p = subprocess.run([sys.executable, os.path.join(EVAL, "run_bench.py"), crash, outdir,
                                "1"], capture_output=True, text=True, env=env)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(outdir, "summary.csv"), newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["valid"], "False")
            self.assertEqual(rows[0]["n"], "0")


if __name__ == "__main__":
    unittest.main()
