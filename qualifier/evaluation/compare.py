"""Reproducible baseline-vs-solver comparison (qualifier).

Same inputs, same seed, per-file wall-clock timeout, bounded CPU (--workers, BLAS threads=1).
Per file and solver: wall, n, WA = L*W - n*A_set, valid. Invalid / crashed / timed-out
runs count as n=0, WA=L*W (full waste).

  python run.py bench --limit 10 --time 20 --timeout 40 --out runs/cmp
"""
import argparse
import csv
import json
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, SUBMISSION, default_train_dir, train_files  # noqa: E402
from submission.validator import validate  # noqa: E402

ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")


def run_cmd(cmd, timeout):
    """Run cmd in its own process group; kill the whole group on timeout. -> (wall, status)."""
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
                         env=ENV, start_new_session=True)
    try:
        _, err = p.communicate(timeout=timeout)
        status = "ok" if p.returncode == 0 else "crash"
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        status = "timeout"
    return time.time() - t0, status


def evaluate(inp_path, out_path, status):
    inp = json.load(open(inp_path, encoding="utf-8"))
    LW = float(inp["L"]) * float(inp["W"])
    if status != "ok" or not os.path.exists(out_path):
        return dict(valid=False, n=0, WA=LW, ub=0, err=status)
    try:
        r = validate(inp, json.load(open(out_path, encoding="utf-8")))
    except Exception as e:  # unreadable output
        return dict(valid=False, n=0, WA=LW, ub=0, err=repr(e)[:60])
    if not r["valid"]:
        return dict(valid=False, n=0, WA=LW, ub=r["upper_bound"], err=r["errors"][0][:60])
    return dict(valid=True, n=r["n"], WA=r["WA"], ub=r["upper_bound"], err="")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--train", default=None, help="folder with set_*.json (default: auto)")
    ap.add_argument("--limit", type=int, default=10, help="first N files (sorted)")
    ap.add_argument("--time", type=float, default=20.0, help="solver --time budget (s)")
    ap.add_argument("--timeout", type=float, default=None, help="per-file wall limit (default time+15)")
    ap.add_argument("--workers", type=int, default=2, help="solver processes (CPU bound)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(ROOT, "runs", "compare"))
    a = ap.parse_args(argv)
    timeout = a.timeout or a.time + 15
    os.makedirs(a.out, exist_ok=True)
    solvers = {
        "baseline": [sys.executable, os.path.join(ROOT, "evaluation", "baseline.py")],
        "solver": None,
    }
    rows, tot = [], {k: dict(n=0, WA=0.0, bad=0) for k in solvers}
    files = train_files(a.train, a.limit)
    if not files:
        print(f"error: no set_*.json benchmark files found in {a.train or default_train_dir()}",
              file=sys.stderr)
        return 2
    for f in files:
        name = os.path.basename(f)[:-5]
        for sname in solvers:
            out = os.path.join(a.out, f"{name}.{sname}.json")
            if os.path.exists(out):
                os.remove(out)
            if sname == "baseline":
                cmd = solvers[sname] + [f, out]
            else:
                cmd = [sys.executable, os.path.join(SUBMISSION, "solve.py"), f, out, "--time",
                       str(a.time), "--seed", str(a.seed), "--workers", str(a.workers)]
            wall, status = run_cmd(cmd, timeout)
            r = evaluate(f, out, status)
            rows.append([name, sname, f"{wall:.1f}", r["n"], f"{r['WA']:.0f}", r["valid"], r["err"]])
            t = tot[sname]
            t["n"] += r["n"]; t["WA"] += r["WA"]; t["bad"] += (not r["valid"])
            print(*rows[-1], flush=True)
    with open(os.path.join(a.out, "compare.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "solver", "wall_s", "n", "WA_mm2", "valid", "note"])
        w.writerows(rows)
    print("\nTOTAL (invalid/timeout = n 0, WA L*W)")
    for k, t in tot.items():
        print(f"  {k:9s} n={t['n']}  WA={t['WA']:.0f} mm2  invalid={t['bad']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
