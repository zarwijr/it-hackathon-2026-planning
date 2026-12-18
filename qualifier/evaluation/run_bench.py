"""Run a solver on the first N train files, validate every output, write a CSV.

Usage: python run_bench.py SOLVER.py OUTDIR [N=30] [extra solver args...]
  e.g. python evaluation/run_bench.py evaluation/baseline.py out_baseline 30
       python evaluation/run_bench.py submission/solve.py out_final 30 --time 15
"""
import csv
import glob
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, SUBMISSION, default_train_dir  # noqa: E402
from submission.validator import validate  # noqa: E402

TRAIN = default_train_dir()
TIMEOUT = 120.0   # hard per-file wall limit (s)


def main():
    solver, outdir = sys.argv[1], sys.argv[2]
    n_files = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    extra = sys.argv[4:]
    os.makedirs(outdir, exist_ok=True)
    # freeze the solver: run a snapshot copy so later edits do not affect this run
    import shutil
    snap = os.path.join(outdir, "_snapshot")
    os.makedirs(snap, exist_ok=True)
    for fn in (solver, os.path.join(SUBMISSION, "validator.py"), os.path.join(SUBMISSION, "site_check.py")):
        shutil.copy(fn, snap)
    solver = os.path.join(snap, os.path.basename(solver))
    files = sorted(glob.glob(os.path.join(TRAIN, "set_*.json")))[:n_files]
    if not files:
        print(f"error: no set_*.json benchmark files found in {TRAIN}", file=sys.stderr)
        return 2
    rows = []
    tot_n = tot_ub = invalid = 0
    for f in files:
        name = os.path.basename(f)
        out = os.path.join(outdir, name)
        if os.path.exists(out):      # stale output must not be validated as a fresh result
            os.remove(out)
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, solver, f, out] + extra,
                               capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired as e:
            p = subprocess.CompletedProcess(e.cmd, -9, "", "timeout")
            if os.path.exists(out):
                os.remove(out)
        dt = time.time() - t0
        inp = json.load(open(f, encoding="utf-8"))
        try:
            res = validate(inp, json.load(open(out, encoding="utf-8")))
        except Exception as e:  # missing / broken output
            res = {"valid": False, "n": 0, "upper_bound": 0, "errors": [repr(e)], "utilization": 0}
        if not res["valid"]:
            invalid += 1
        tot_n += res["n"]
        tot_ub += res["upper_bound"]
        rows.append([name, res["n"], res["upper_bound"], f"{res['n']/max(res['upper_bound'],1):.3f}",
                     f"{res['utilization']:.4f}", f"{dt:.1f}", res["valid"],
                     (res["errors"][0] if res["errors"] else "")[:80]])
        print(*rows[-1], (p.stderr.strip().splitlines() or [""])[-1][:100], flush=True)
    with open(os.path.join(outdir, "summary.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "n", "upper_bound", "n/ub", "utilization", "time_s", "valid", "first_error"])
        w.writerows(rows)
    print(f"\nTOTAL n={tot_n}  UB={tot_ub}  ratio={tot_n/max(tot_ub, 1):.4f}  invalid={invalid}/{len(files)}  "
          f"mean_time={sum(float(r[5]) for r in rows)/max(len(rows), 1):.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
