#!/usr/bin/env python3
"""Entry point (qualifier stage). Works from any cwd.

  python run.py solve INPUT [OUTPUT] [--time S] [--seed N] [--workers N] [--verbose] [--right-angles]
  python run.py check INPUT OUTPUT            # exit 0 = valid, 1 = invalid
  python run.py test                          # unit + regression tests
  python run.py bench [--limit N --time S --timeout S --workers N --seed N --out DIR --train DIR]
  python run.py render INPUT OUTPUT [PNG]     # headless PNG
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STAGE = "qualifier"      # final-round code will live in final/ (see final/README.md)
SUB = os.path.join(ROOT, "submission")
EVAL = os.path.join(ROOT, "evaluation")
sys.path.insert(0, ROOT)
sys.path.insert(0, EVAL)


def _abs(p):
    return os.path.abspath(p)


def cmd_solve(args):
    import argparse
    ap = argparse.ArgumentParser(prog="run.py solve")
    ap.add_argument("input")
    ap.add_argument("output", nargs="?")
    ap.add_argument("--time", type=float, default=100.0, help="budget in seconds (default 100)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--right-angles", action="store_true")
    a = ap.parse_args(args)
    out = a.output or os.path.join(ROOT, "runs", os.path.basename(a.input))
    os.makedirs(os.path.dirname(_abs(out)), exist_ok=True)
    cmd = [sys.executable, os.path.join(SUB, "solve.py"), _abs(a.input), _abs(out),
           "--time", str(a.time), "--seed", str(a.seed)]
    if a.workers is not None:
        cmd += ["--workers", str(a.workers)]
    if a.verbose:
        cmd.append("--verbose")
    if a.right_angles:
        cmd.append("--right-angles")
    rc = subprocess.call(cmd)
    if rc == 0:
        print(f"wrote {out}")
    return rc


def cmd_check(args):
    if len(args) != 2:
        print(__doc__); return 2
    from submission.validator import validate
    try:
        inp = json.load(open(args[0], encoding="utf-8"))
        out = json.load(open(args[1], encoding="utf-8"))
        res = validate(inp, out)
    except Exception as e:
        print(json.dumps({"valid": False, "errors": [f"cannot check: {e!r}"]}))
        return 1
    print(json.dumps(res, indent=2))
    return 0 if res["valid"] else 1


def cmd_test(args):
    import unittest
    suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
    r = unittest.TextTestRunner(verbosity=1).run(suite)
    rc = 0 if r.wasSuccessful() else 1
    # legacy validator tests (plain script)
    rc |= subprocess.call([sys.executable, os.path.join(EVAL, "test_validator.py")])
    return rc


def cmd_bench(args):
    import compare
    return compare.main(args)


def cmd_render(args):
    if len(args) < 2:
        print(__doc__); return 2
    import render
    png = args[2] if len(args) > 2 else os.path.join(ROOT, "runs", "render.png")
    os.makedirs(os.path.dirname(_abs(png)), exist_ok=True)
    render.render(args[0], args[1], png)
    print(f"wrote {png}")
    return 0


CMDS = {"solve": cmd_solve, "check": cmd_check, "test": cmd_test,
        "bench": cmd_bench, "render": cmd_render}


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__)
        return 2
    return CMDS[sys.argv[1]](sys.argv[2:]) or 0


if __name__ == "__main__":
    sys.exit(main())
