"""Exact vector validator for the IT Hackathon 2026 nesting problem.

Written from the official statement ("Quy uoc hinh hoc va cach checker kiem tra"),
because rehearsal_kit_R5/validator.py was not available in the shared folder.

Rules implemented (statement wording):
  * rigid copy: for each polygon, fit the best rotation+translation from the input
    polygon to the submitted vertices (vertex mean + complex-number rotation);
    every submitted vertex must be within EPS = 1e-6 mm of the fitted copy.
    All later checks use the fitted copy.
  * inside: the whole piece lies in [-EPS, L+EPS] x [-EPS, W+EPS].
    circle: r - EPS <= x <= L - r + EPS (same for y).
  * gap: Euclidean distance between ANY two pieces >= g - EPS (g = 1 mm),
    intersecting / touching / nested pieces have distance 0.
  * sets: pieces with the same set_id form a set; each set must contain every piece
    type with exactly its quantity. n = number of distinct set_id values.
  * one violation -> invalid, n = 0, WA = L*W. Empty placements are valid (n = 0).

Usage:  python validator.py input.json output.json
"""
import json
import math
import sys

import numpy as np
from shapely import STRtree
from shapely.geometry import Point, Polygon, box

EPS = 1e-6
GAP = 1.0


def polygon_area(v):
    v = np.asarray(v, dtype=float)
    x, y = v[:, 0], v[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def piece_area(p):
    if "radius" in p:
        return math.pi * float(p["radius"]) ** 2
    return polygon_area(p["vertices"])


def fit_rigid(P, Q):
    """Best rotation+translation mapping P onto Q (least squares, no reflection).
    Returns (fitted vertices, max deviation)."""
    P = np.asarray(P, dtype=float)
    Q = np.asarray(Q, dtype=float)
    mp, mq = P.mean(axis=0), Q.mean(axis=0)
    p = (P[:, 0] - mp[0]) + 1j * (P[:, 1] - mp[1])
    q = (Q[:, 0] - mq[0]) + 1j * (Q[:, 1] - mq[1])
    s = np.sum(q * np.conj(p))
    if abs(s) == 0.0:
        z = 1.0 + 0j
    else:
        z = s / abs(s)
    f = z * p
    F = np.stack([f.real + mq[0], f.imag + mq[1]], axis=1)
    dev = float(np.max(np.hypot(F[:, 0] - Q[:, 0], F[:, 1] - Q[:, 1])))
    return F, dev


def validate(inp, out, max_errors=50):
    L, W = float(inp["L"]), float(inp["W"])
    types = {p["id"]: p for p in inp["pieces"]}
    A_set = sum(piece_area(p) * p["quantity"] for p in inp["pieces"])
    errors = []

    def err(msg):
        if len(errors) < max_errors:
            errors.append(msg)

    placements = out.get("placements") if isinstance(out, dict) else None
    if not isinstance(placements, list):
        return _result(False, 0, L, W, A_set, ["output has no 'placements' list"])

    geoms = []      # shapely geometry of the fitted piece (Polygon or Point)
    radii = []      # radius for circles, None for polygons
    sets = {}
    for k, pl in enumerate(placements):
        tag = f"placement #{k}"
        if not isinstance(pl, dict):
            err(f"{tag}: not an object"); continue
        sid = pl.get("set_id")
        pid = pl.get("piece_id")
        if not isinstance(sid, int) or isinstance(sid, bool):
            err(f"{tag}: set_id must be an integer"); continue
        if not isinstance(pid, str) or pid not in types:
            err(f"{tag}: unknown piece_id {pid!r}"); continue
        tag = f"placement #{k} (set {sid}, {pid})"
        t = types[pid]
        sets.setdefault(sid, {}).setdefault(pid, 0)
        sets[sid][pid] += 1
        if "radius" in t:
            r = float(t["radius"])
            c = pl.get("center")
            if not (isinstance(c, (list, tuple)) and len(c) == 2):
                err(f"{tag}: circle needs 'center' [x, y]"); continue
            try:
                x, y = float(c[0]), float(c[1])
            except (TypeError, ValueError):
                err(f"{tag}: non-numeric center"); continue
            if not all(map(math.isfinite, (x, y))):
                err(f"{tag}: non-finite center"); continue
            if not (r - EPS <= x <= L - r + EPS and r - EPS <= y <= W - r + EPS):
                err(f"{tag}: circle outside the cloth (center {x:.6f},{y:.6f}, r={r})")
            geoms.append(Point(x, y)); radii.append(r)
        else:
            Q = pl.get("vertices")
            P = t["vertices"]
            if not isinstance(Q, list) or len(Q) != len(P):
                err(f"{tag}: needs exactly {len(P)} vertices, got "
                    f"{len(Q) if isinstance(Q, list) else 'none'}"); continue
            try:
                Qa = np.asarray(Q, dtype=float)
            except (TypeError, ValueError):
                err(f"{tag}: bad vertex list"); continue
            if Qa.shape != (len(P), 2) or not np.all(np.isfinite(Qa)):
                err(f"{tag}: bad vertex list"); continue
            F, dev = fit_rigid(P, Qa)
            if dev > EPS:
                err(f"{tag}: not a rotated+translated copy of the input "
                    f"(max deviation {dev:.3g} mm; flip, scaling or vertex order change?)")
                continue
            if (F[:, 0].min() < -EPS or F[:, 0].max() > L + EPS or
                    F[:, 1].min() < -EPS or F[:, 1].max() > W + EPS):
                err(f"{tag}: polygon outside the cloth (bbox "
                    f"{F[:,0].min():.6f},{F[:,1].min():.6f} .. {F[:,0].max():.6f},{F[:,1].max():.6f})")
            geoms.append(Polygon(F)); radii.append(None)

    # complete sets
    for sid, cnt in sorted(sets.items()):
        for pid, t in types.items():
            got = cnt.get(pid, 0)
            if got != t["quantity"]:
                err(f"set {sid}: piece {pid} count {got}, required {t['quantity']}")

    # pairwise gap (only when all pieces were parsed; otherwise already invalid)
    if geoms:
        min_gap = _check_gaps(geoms, radii, err)
    else:
        min_gap = None

    valid = not errors
    n = len(sets) if valid else 0
    res = _result(valid, n, L, W, A_set, errors)
    res["min_gap"] = min_gap
    return res


def _pair_distance(g1, r1, g2, r2):
    d = g1.distance(g2)
    if r1 is not None:
        d -= r1
    if r2 is not None:
        d -= r2
    return d


def _check_gaps(geoms, radii, err):
    # search area: circles use a bounding box (a superset of the disc, unlike a buffered
    # inscribed polygon) so no candidate pair within the gap can be missed
    search = [g if r is None else box(g.x - r - 1.0, g.y - r - 1.0, g.x + r + 1.0, g.y + r + 1.0)
              for g, r in zip(geoms, radii)]
    tree = STRtree(search)
    a_idx, b_idx = tree.query(search, predicate="dwithin", distance=GAP + 0.01)
    min_gap = math.inf
    for a, b in zip(a_idx, b_idx):
        if a >= b:
            continue
        d = _pair_distance(geoms[a], radii[a], geoms[b], radii[b])
        min_gap = min(min_gap, d)
        if d < GAP - EPS:
            err(f"pieces #{a} and #{b}: distance {max(d, 0.0):.9f} mm < {GAP} mm")
    return min_gap if math.isfinite(min_gap) else None   # None keeps the JSON standard


def _result(valid, n, L, W, A_set, errors):
    WA = L * W - n * A_set
    return {
        "valid": valid,
        "n": n,
        "WA": WA,
        "utilization": n * A_set / (L * W),
        "A_set": A_set,
        "upper_bound": int(L * W // A_set) if A_set > 0 else 0,
        "errors": errors,
    }


def main():
    if len(sys.argv) != 3:
        print("usage: python validator.py input.json output.json")
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as f:
        inp = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        out = json.load(f)
    res = validate(inp, out)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["valid"] else 1)


if __name__ == "__main__":
    main()
