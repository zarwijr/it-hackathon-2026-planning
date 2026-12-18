"""Baseline: conservative bounding-box shelf packing (0/90 deg), set by set.
Re-implementation of the team's fallback algorithm (Notes-10-12-2026.pdf, section 4),
because rehearsal_kit_R5/baseline.py was not available.

Usage: python baseline.py input.json output.json
"""
import json
import math
import sys

import numpy as np

GAP = 1.001


def main(inp_path, out_path):
    inp = json.load(open(inp_path, encoding="utf-8"))
    L, W = float(inp["L"]), float(inp["W"])
    items = []
    for p in inp["pieces"]:
        if "radius" in p:
            r = float(p["radius"])
            items += [(p["id"], None, 2 * r, 2 * r, r)] * p["quantity"]
        else:
            v = np.asarray(p["vertices"], float)
            items += [(p["id"], v, np.ptp(v[:, 0]), np.ptp(v[:, 1]), None)] * p["quantity"]
    # sort by bbox height (larger dimension laid along x -> smaller height)
    items.sort(key=lambda t: -min(t[2], t[3]))

    placements = []
    row_y, row_h, cur_x = 0.0, 0.0, 0.0
    set_id = 0
    while True:
        state = (row_y, row_h, cur_x)
        trial = []
        ok = True
        for pid, v, w, h, r in items:
            # prefer the orientation with the smaller height (rotate 90 if taller than wide)
            rot = h > w
            ww, hh = (h, w) if rot else (w, h)
            if cur_x + ww > L:                       # new shelf
                row_y, row_h, cur_x = row_y + row_h + GAP, 0.0, 0.0
            if row_y + hh > W or ww > L:
                ok = False
                break
            x0, y0 = cur_x, row_y
            if r is not None:
                trial.append({"piece_id": pid, "center": [x0 + r, y0 + r]})
            else:
                vv = v[:, ::-1] * [-1, 1] if rot else v.copy()   # rotate +90: (x,y)->(-y,x)
                vv = vv - vv.min(axis=0) + [x0, y0]
                trial.append({"piece_id": pid, "vertices": vv.tolist()})
            cur_x += ww + GAP
            row_h = max(row_h, hh)
        if not ok:
            row_y, row_h, cur_x = state
            break
        set_id += 1
        for t in trial:
            t["set_id"] = set_id
            placements.append(t)
    json.dump({"placements": placements}, open(out_path, "w", encoding="utf-8"))
    return set_id


if __name__ == "__main__":
    print(main(sys.argv[1], sys.argv[2]))
