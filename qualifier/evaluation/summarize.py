"""Summarize a compare CSV (evaluation/compare.py output) into JSON.

Usage:
  python evaluation/summarize.py evidence/compare-100.csv [-o summary.json]
                                 [--baseline baseline] [--candidate solver]

Output: per-group counts (cases, valid, n, WA_mm2, wall mean/max), plus the
per-case comparison candidate vs baseline (n_better / WA_better and a list of
per-case improvements). Only stdlib; reads the CSV, never runs a solver.
"""
import argparse
import csv
import json
import sys


def _bool(s):
    return str(s).strip().lower() in ("true", "1", "yes")


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    need = {"file", "solver", "wall_s", "n", "WA_mm2", "valid"}
    if not rows:
        raise ValueError("empty CSV")
    missing = need - set(rows[0])
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    return [dict(file=r["file"], solver=r["solver"], wall=float(r["wall_s"]),
                 n=int(r["n"]), WA=float(r["WA_mm2"]), valid=_bool(r["valid"]))
            for r in rows]


def summarize(rows, baseline="baseline", candidate="solver"):
    groups = {}
    for r in rows:
        groups.setdefault(r["solver"], []).append(r)
    out = {"groups": {}}
    for name, rs in groups.items():
        walls = [r["wall"] for r in rs]
        out["groups"][name] = {
            "cases": len(rs),
            "valid": sum(r["valid"] for r in rs),
            "n": sum(r["n"] for r in rs),
            "WA_mm2": round(sum(r["WA"] for r in rs)),
            "wall_mean_s": round(sum(walls) / len(walls), 3),
            "wall_max_s": max(walls),
        }
    if baseline in groups and candidate in groups:
        b = {r["file"]: r for r in groups[baseline]}
        c = {r["file"]: r for r in groups[candidate]}
        per_case = []
        for f in sorted(set(b) & set(c)):
            per_case.append({"file": f,
                             "n_gain": c[f]["n"] - b[f]["n"],
                             "WA_reduction_mm2": round(b[f]["WA"] - c[f]["WA"])})
        out["comparison"] = {
            "n_better": sum(p["n_gain"] > 0 for p in per_case),
            "WA_better": sum(p["WA_reduction_mm2"] > 0 for p in per_case),
            "only_in_one_group": sorted(set(b) ^ set(c)),
            "per_case": per_case,
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("csv", help="compare CSV path")
    ap.add_argument("-o", "--out", default=None, help="write JSON here (default: stdout)")
    ap.add_argument("--baseline", default="baseline", help="baseline group name")
    ap.add_argument("--candidate", default="solver", help="candidate group name")
    a = ap.parse_args(argv)
    try:
        res = summarize(load_rows(a.csv), a.baseline, a.candidate)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    text = json.dumps(res, indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
