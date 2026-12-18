"""Luồng ghép: đọc JSON -> solve.py -> validator.py -> log + CSV.

Chạy 1 file : python evaluation/pipeline.py data/repo/train/set_000003.json -o out/ --time 40
Chạy thư mục: python evaluation/pipeline.py data/repo/train/ -o out/ --limit 5 --time 20
Kết quả: out/<tên file>.json, out/pipeline.log, out/summary.csv
"""
import argparse, csv, glob, json, logging, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, SUBMISSION  # noqa: E402
from submission.validator import validate  # noqa: E402
log = logging.getLogger("pipeline")


def run_one(inp, outdir, t_budget, extra):
    name = os.path.basename(inp)
    out = os.path.join(outdir, name)
    if os.path.exists(out):      # stale output from an earlier run must not count as a result
        os.remove(out)
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, os.path.join(SUBMISSION, "solve.py"), inp, out,
                            "--time", str(t_budget)] + extra, capture_output=True, text=True,
                           timeout=t_budget + 20)
    except subprocess.TimeoutExpired as e:
        p = subprocess.CompletedProcess(e.cmd, -9, "", "timeout")
        if os.path.exists(out):
            os.remove(out)
    dt = time.time() - t0
    try:   # kiểm tra lại độc lập bằng validator
        res = validate(json.load(open(inp, encoding="utf-8")),
                       json.load(open(out, encoding="utf-8")))
    except Exception as e:
        res = {"valid": False, "n": 0, "upper_bound": 0, "errors": [repr(e)]}
        if p.stderr:
            log.error("solve.py stderr: %s", p.stderr.strip().splitlines()[-1])
    ub = max(res["upper_bound"], 1)
    log.info("%s | sets=%s/%s (%.3f) | valid=%s | %.1fs", name, res["n"], res["upper_bound"],
             res["n"] / ub, res["valid"], dt)
    return [name, res["n"], res["upper_bound"], f"{res['n']/ub:.3f}", res["valid"], f"{dt:.1f}",
            (res["errors"][0] if res["errors"] else "")[:80]]


def main():
    ap = argparse.ArgumentParser(description="Pipeline: JSON -> solve -> validate")
    ap.add_argument("input", help="file JSON hoặc thư mục chứa set_*.json")
    ap.add_argument("-o", "--output", required=True, help="thư mục output")
    ap.add_argument("--time", type=float, default=80.0, help="ngân sách giây cho mỗi file")
    ap.add_argument("--limit", type=int, default=None, help="chỉ chạy N file đầu")
    args, extra = ap.parse_known_args()   # tham số thừa (vd --workers 4) chuyển cho solve.py
    os.makedirs(args.output, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", handlers=[
        logging.StreamHandler(), logging.FileHandler(os.path.join(args.output, "pipeline.log"), encoding="utf-8")])
    files = (sorted(glob.glob(os.path.join(args.input, "set_*.json")))[: args.limit]
             if os.path.isdir(args.input) else [args.input])
    if not files:
        print(f"error: no set_*.json benchmark files found at {args.input}", file=sys.stderr)
        return 2
    rows = [run_one(f, args.output, args.time, extra) for f in files]
    with open(os.path.join(args.output, "summary.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "n", "upper_bound", "n/ub", "valid", "time_s", "first_error"])
        w.writerows(rows)
    tot = sum(r[1] for r in rows); ub = sum(r[2] for r in rows)
    log.info("TONG n=%d UB=%d ratio=%.3f invalid=%d/%d", tot, ub, tot / max(ub, 1),
             sum(1 for r in rows if not r[4]), len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
