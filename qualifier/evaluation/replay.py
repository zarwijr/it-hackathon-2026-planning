"""Replay saved solver outputs through the candidate validator and cross-check a compare CSV.

Usage:
  python evaluation/replay.py --csv evidence/compare-100.csv \
      --train ../data/train --outputs runs/final100 [--json replay.json] [--wa-tol 1.0]

For every CSV row (file, solver) it validates <outputs>/<file>.<solver>.json against
<train>/<file>.json with submission.validator.validate, then compares n exactly and
WA within --wa-tol mm2 (CSV WA is rounded to an integer). Invalid/missing output
counts as n=0, WA=L*W, as in compare.py. Exit code: 0 = all match, 1 = mismatch,
2 = usage/IO error. Runs only the validator (no solver); it is cheap.
"""
import argparse
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from submission.validator import validate  # noqa: E402


def _bool(s):
    return str(s).strip().lower() in ("true", "1", "yes")


def replay_one(inp_path, out_path):
    """-> (valid, n, WA) with compare.py semantics for bad/missing outputs."""
    with open(inp_path, encoding="utf-8") as fh:
        inp = json.load(fh)
    LW = float(inp["L"]) * float(inp["W"])
    if not os.path.exists(out_path):
        return False, 0, LW
    try:
        with open(out_path, encoding="utf-8") as fh:
            r = validate(inp, json.load(fh))
    except Exception:
        return False, 0, LW
    if not r["valid"]:
        return False, 0, LW
    return True, r["n"], r["WA"]


def compare_row(row, valid, n, WA, wa_tol):
    """Return list of mismatch strings (empty if consistent)."""
    bad = []
    if _bool(row["valid"]) != valid:
        bad.append(f"valid csv={row['valid']} replay={valid}")
    if int(row["n"]) != n:
        bad.append(f"n csv={row['n']} replay={n}")
    if abs(float(row["WA_mm2"]) - WA) > wa_tol:
        bad.append(f"WA csv={row['WA_mm2']} replay={WA:.3f}")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--csv", required=True, help="compare CSV")
    ap.add_argument("--train", required=True, help="folder with <file>.json inputs")
    ap.add_argument("--outputs", required=True, help="folder with <file>.<solver>.json outputs")
    ap.add_argument("--json", default=None, help="write replay report JSON here")
    ap.add_argument("--wa-tol", type=float, default=1.0, help="abs WA tolerance in mm2 (default 1.0)")
    a = ap.parse_args(argv)
    t0 = time.time()
    try:
        with open(a.csv, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        counts, mismatches = {}, []
        for row in rows:
            f, s = row["file"], row["solver"]
            counts[s] = counts.get(s, 0) + 1
            valid, n, WA = replay_one(os.path.join(a.train, f + ".json"),
                                      os.path.join(a.outputs, f"{f}.{s}.json"))
            bad = compare_row(row, valid, n, WA, a.wa_tol)
            if bad:
                mismatches.append({"file": f, "solver": s, "diff": bad})
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    rep = {"counts": counts, "mismatches": mismatches, "elapsed_s": time.time() - t0}
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh)
    print(json.dumps(rep, indent=2))
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
