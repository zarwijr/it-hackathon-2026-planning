import csv
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "evaluation"))
sys.path.insert(0, ROOT)
import summarize  # noqa: E402
import replay  # noqa: E402

HEADER = ["file", "solver", "wall_s", "n", "WA_mm2", "valid", "note"]
CSV_ROWS = [
    HEADER,
    ["a", "baseline", "0.1", "1", "900", "True", ""],
    ["a", "solver", "10.0", "2", "800", "True", ""],
    ["b", "baseline", "0.3", "3", "700", "True", ""],
    ["b", "solver", "20.0", "3", "700", "True", ""],
]


def write_csv(path, rows):
    with open(path, "w", newline="") as fh:
        csv.writer(fh).writerows(rows)


class SummarizeTest(unittest.TestCase):
    def test_summary(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.csv")
            write_csv(p, CSV_ROWS)
            res = summarize.summarize(summarize.load_rows(p))
        g = res["groups"]
        self.assertEqual(g["solver"]["n"], 5)
        self.assertEqual(g["baseline"]["WA_mm2"], 1600)
        self.assertEqual(g["solver"]["wall_mean_s"], 15.0)
        self.assertEqual(g["solver"]["wall_max_s"], 20.0)
        self.assertEqual(res["comparison"]["n_better"], 1)
        self.assertEqual(res["comparison"]["WA_better"], 1)
        self.assertEqual(res["comparison"]["per_case"][0],
                         {"file": "a", "n_gain": 1, "WA_reduction_mm2": 100})

    def test_cli_bad_csv(self):
        self.assertEqual(summarize.main(["/nonexistent.csv"]), 2)


class ReplayTest(unittest.TestCase):
    def test_compare_row_tolerance(self):
        row = {"valid": "True", "n": "2", "WA_mm2": "800"}
        self.assertEqual(replay.compare_row(row, True, 2, 800.4, 1.0), [])
        self.assertEqual(len(replay.compare_row(row, True, 2, 802.0, 1.0)), 1)
        self.assertEqual(len(replay.compare_row(row, True, 3, 800.0, 1.0)), 1)

    def test_missing_output_gives_mismatch_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            inp = {"L": 10, "W": 10, "pieces": [
                {"id": "r", "type": "polygon", "quantity": 1,
                 "vertices": [[0, 0], [1, 0], [1, 1], [0, 1]]}]}
            with open(os.path.join(d, "a.json"), "w") as fh:
                json.dump(inp, fh)
            self.assertEqual(replay.replay_one(os.path.join(d, "a.json"),
                                               os.path.join(d, "none.json")),
                             (False, 0, 100.0))
            p = os.path.join(d, "c.csv")
            write_csv(p, [HEADER, ["a", "solver", "1", "1", "99", "True", ""]])
            self.assertEqual(replay.main(["--csv", p, "--train", d, "--outputs", d]), 1)


if __name__ == "__main__":
    unittest.main()
