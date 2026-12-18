"""Emulation of the contest WEBSITE's gap test (float path), ported from its JS bundle
(it-hackathon-2026.vercel.app, functions ln/cn/un/mt/st), used to predict false alarms.

Known difference vs. the statement's exact distance: in `un`, two segments whose cross
product is <= 1e-12 (parallel) are reported as INTERSECTING whenever an endpoint lies in
both bounding boxes (+-1e-9), even if they are millimetres apart. Copies of one piece in
the same orientation have exactly parallel edges, so the website can flag pairs that are
really > 1 mm apart.

Usage: python site_check.py input.json output.json
"""
import json
import sys

import numpy as np
from shapely import STRtree
from shapely.geometry import Polygon

GAP = 1.0
EPS = 1e-6


def _seg_hits(A, B):
    """Vectorised port of un(e,t,n,i) for all edge pairs of polygons A, B (float path).
    Returns a boolean matrix [edges of A x edges of B]."""
    e, t = A, np.roll(A, -1, axis=0)
    n, i = B, np.roll(B, -1, axis=0)
    E0, E1 = e[:, None, :], t[:, None, :]
    N0, N1 = n[None, :, :], i[None, :, :]
    # bounding-box rejection with 1e-5 tolerance
    sep = ((np.maximum(E0[..., 0], E1[..., 0]) < np.minimum(N0[..., 0], N1[..., 0]) - 1e-5) |
           (np.maximum(N0[..., 0], N1[..., 0]) < np.minimum(E0[..., 0], E1[..., 0]) - 1e-5) |
           (np.maximum(E0[..., 1], E1[..., 1]) < np.minimum(N0[..., 1], N1[..., 1]) - 1e-5) |
           (np.maximum(N0[..., 1], N1[..., 1]) < np.minimum(E0[..., 1], E1[..., 1]) - 1e-5))
    r = E1[..., 0] - E0[..., 0]
    o = E1[..., 1] - E0[..., 1]
    a = N1[..., 0] - N0[..., 0]
    c = N1[..., 1] - N0[..., 1]
    m = r * c - o * a
    with np.errstate(divide="ignore", invalid="ignore"):
        h = ((N0[..., 0] - E0[..., 0]) * o - (N0[..., 1] - E0[..., 1]) * r) / m
        f = ((N0[..., 0] - E0[..., 0]) * c - (N0[..., 1] - E0[..., 1]) * a) / m
    cross_hit = (f >= -1e-9) & (f <= 1 + 1e-9) & (h >= -1e-9) & (h <= 1 + 1e-9)

    def in_both(P):     # et(P, e, t, n, i): P inside both bounding boxes (+-1e-9)
        return ((P[..., 0] >= np.minimum(E0[..., 0], E1[..., 0]) - 1e-9) &
                (P[..., 0] <= np.maximum(E0[..., 0], E1[..., 0]) + 1e-9) &
                (P[..., 1] >= np.minimum(E0[..., 1], E1[..., 1]) - 1e-9) &
                (P[..., 1] <= np.maximum(E0[..., 1], E1[..., 1]) + 1e-9) &
                (P[..., 0] >= np.minimum(N0[..., 0], N1[..., 0]) - 1e-9) &
                (P[..., 0] <= np.maximum(N0[..., 0], N1[..., 0]) + 1e-9) &
                (P[..., 1] >= np.minimum(N0[..., 1], N1[..., 1]) - 1e-9) &
                (P[..., 1] <= np.maximum(N0[..., 1], N1[..., 1]) + 1e-9))

    shp = m.shape
    par_hit = (in_both(np.broadcast_to(E0, shp + (2,))) | in_both(np.broadcast_to(E1, shp + (2,))) |
               in_both(np.broadcast_to(N0, shp + (2,))) | in_both(np.broadcast_to(N1, shp + (2,))))
    parallel = np.abs(m) <= 1e-12
    return ~sep & np.where(parallel, par_hit, cross_hit), ~sep & parallel & par_hit


def _point_in(p, P):
    x, y = p
    xi, yi = P[:, 0], P[:, 1]
    xj, yj = np.roll(xi, 1), np.roll(yi, 1)
    cond = (yj > y) != (yi > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xc = (xi - xj) * (y - yj) / (yi - yj) + xj
    return bool(np.sum(cond & (x < xc)) % 2)


def _seg_point_d2(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    c = dx * dx + dy * dy
    with np.errstate(divide="ignore", invalid="ignore"):
        m = np.clip(((px - ax) * dx + (py - ay) * dy) / c, 0, 1)
    m = np.where(c == 0, 0.0, m)
    return (px - (ax + m * dx)) ** 2 + (py - (ay + m * dy)) ** 2


def site_pair_ok(A, B, gap=GAP):
    """Port of ln(A, B, gap - 1e-6). Returns (ok, reason)."""
    n = max(0.0, gap - EPS)
    hits, par = _seg_hits(A, B)
    if hits.any():
        return False, ("parallel-segment false positive" if (par & hits).any() and
                       not (hits & ~par).any() else "segments intersect")
    if _point_in(A[0], B) or _point_in(B[0], A):
        return False, "contained"
    a0, a1 = A, np.roll(A, -1, axis=0)
    b0, b1 = B, np.roll(B, -1, axis=0)
    d1 = _seg_point_d2(A[:, None, 0], A[:, None, 1], b0[None, :, 0], b0[None, :, 1], b1[None, :, 0], b1[None, :, 1])
    d2 = _seg_point_d2(B[:, None, 0], B[:, None, 1], a0[None, :, 0], a0[None, :, 1], a1[None, :, 0], a1[None, :, 1])
    if np.sqrt(min(d1.min(), d2.min())) + 1e-10 < n:
        return False, "distance < 1 mm"
    return True, ""


def site_check(out, near=5.0):
    """Return list of (i, j, reason) the website would flag (polygons only)."""
    pls = out["placements"]
    idx = [k for k, p in enumerate(pls) if "vertices" in p]
    polys = [np.asarray(pls[k]["vertices"], float) for k in idx]
    geoms = [Polygon(v) for v in polys]
    tree = STRtree(geoms)
    a, b = tree.query(geoms, predicate="dwithin", distance=near)
    bad = []
    for x, y in zip(a, b):
        if x >= y:
            continue
        ok, why = site_pair_ok(polys[x], polys[y])
        if not ok:
            bad.append((idx[x], idx[y], why))
    return bad


if __name__ == "__main__":
    out = json.load(open(sys.argv[2], encoding="utf-8"))
    bad = site_check(out)
    for i, j, why in bad:
        print(i, j, out["placements"][i]["set_id"], out["placements"][i]["piece_id"],
              out["placements"][j]["set_id"], out["placements"][j]["piece_id"], why)
    print(f"website-emulated gap flags: {len(bad)}")
