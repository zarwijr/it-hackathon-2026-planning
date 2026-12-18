"""IT Hackathon 2026 - 2D irregular nesting solver.

    python solve.py input.json output.json [--time SECONDS] [--seed S] [--verbose]

Method (everything is computed from the input file; no test detection, no network):
  1. Every piece is offset by 0.5005 mm (an outer polygon of the round offset), so two
     offset pieces that do not overlap are >= 1.001 mm apart.
  2. Every (piece, rotation) is rasterised CONSERVATIVELY on an r-mm grid: a cell is
     marked when its closed square touches the offset piece (exact Minkowski sum with
     the cell square). Pieces sit only on grid positions, so disjoint cell sets imply
     disjoint offset polygons, i.e. a true gap >= 1.001 mm.
  3. All feasible positions of a piece are found at once with an FFT correlation
     between the occupancy grid and the piece mask.
  4. Periodic block: k identical sets are packed into a CYLINDER of circumference P
     (the FFT is circular in x, so wrap-around is exact). P is minimised by binary
     search. A cylinder layout repeats along the cloth with period P with no conflicts
     (also between copies), so the cloth gets m = (L - overhang) / P copies.
  5. Tail: extra complete sets are added with Bottom-Left-Fill into the free space at
     both ends (all-or-nothing per set, several piece orders).
  6. Anytime loop over variants (k, grid size, rotation set, order noise) until the
     time budget; the best layout is kept. A plain left-to-right BLF of the whole cloth
     is run first as a safe fallback.
  7. Final exact check with validator.py (Shapely/GEOS vector distances); any set
     involved in a violation is dropped before writing.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
import shapely
from scipy import fft as sfft
from shapely.geometry import Point, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validator import validate  # noqa: E402

GAP_HALF = 0.5005                     # half of the 1.001 mm safety gap
QS = 2                                # quad segments per quarter circle of offset arcs
OFF_POLY = GAP_HALF / math.cos(math.pi / (4 * QS))   # chords stay outside the true arc


# ============================================================================ geometry
def rot_pts(v, deg):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return np.column_stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1]])


def poly_centroid(v):
    x, y = v[:, 0], v[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    a = cr.sum() / 2.0
    return np.array([((x + x1) * cr).sum() / (6 * a), ((y + y1) * cr).sum() / (6 * a)])


def candidate_angles(v, mode):
    """Rotation candidates. 'std': right angles + minimum-area-rectangle alignment.
    'rich': + longest edges parallel to x. '15': + every multiple of 15 deg."""
    out = [0.0, 90.0, 180.0, 270.0]
    if mode == "right":                  # right angles only (website-importable vertices)
        return out
    hull = Polygon(v).convex_hull
    mrr = np.asarray(hull.minimum_rotated_rectangle.exterior.coords)[:4]
    e = mrr[1] - mrr[0]
    extra = [-math.degrees(math.atan2(e[1], e[0]))]
    if mode in ("rich", "15"):
        d = np.roll(v, -1, axis=0) - v
        lens = np.hypot(d[:, 0], d[:, 1])
        for i in np.argsort(-lens)[:2]:
            extra.append(-math.degrees(math.atan2(d[i, 1], d[i, 0])))
    for a in extra:
        for k in range(4):
            out.append(a + 90 * k)
    if mode == "15":
        out += [15.0 * k for k in range(24)]
    res = []
    for a in out:
        a = a % 360.0
        if all(min(abs(a - b), 360 - abs(a - b)) > 1.0 for b in res):
            res.append(a)
    return res


class Orient:
    """One piece type at one rotation, rasterised for grid size r.
    verts: rotated polygon with bbox corner at (0,0). Mask index a <-> grid column
    (ix - 1 + a) when the bbox corner is put on grid point (ix*r, iy*r)."""
    __slots__ = ("tid", "deg", "verts", "w", "h", "mask", "ma", "mb", "center", "fk", "_ring")

    def __init__(self, tid, deg, verts, w, h, mask, center=None):
        self.tid, self.deg, self.verts, self.w, self.h = tid, deg, verts, w, h
        self._ring = None
        self.mask = mask
        self.ma, self.mb = mask.shape
        self.center = center
        self.fk = {}


def square_minkowski(poly, hr):
    """Exact Minkowski sum of a polygon with the axis-aligned square [-hr, hr]^2."""
    ext = np.asarray(poly.exterior.coords)
    p, q = ext[:-1], ext[1:]
    offs = np.array([[-hr, -hr], [hr, -hr], [hr, hr], [-hr, hr]])
    pts = np.concatenate([p[:, None, :] + offs[None], q[:, None, :] + offs[None]], axis=1)
    hulls = shapely.convex_hull(shapely.multipoints(pts))
    return shapely.union_all(np.concatenate([[poly], hulls]))


def rasterize(off_poly, w, h, r):
    """Cells (closed squares) touching off_poly <=> cell centre inside off_poly (+) square."""
    M = square_minkowski(off_poly, r / 2.0)
    shapely.prepare(M)
    na = int(math.floor((w + 1.0) / r)) + 2
    nb = int(math.floor((h + 1.0) / r)) + 2
    xs = (np.arange(na) - 1 + 0.5) * r
    ys = (np.arange(nb) - 1 + 0.5) * r
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    m = shapely.intersects_xy(M, X.ravel(), Y.ravel()).reshape(na, nb)
    ia = np.nonzero(m.any(axis=1))[0]
    ib = np.nonzero(m.any(axis=0))[0]
    return np.ascontiguousarray(m[: ia[-1] + 1, : ib[-1] + 1].astype(np.float32))


# ============================================================================ problem
class Problem:
    def __init__(self, inp):
        self.L, self.W = float(inp["L"]), float(inp["W"])
        self.types = []
        for p in inp["pieces"]:
            t = {"id": p["id"], "q": int(p["quantity"])}
            if "radius" in p:
                t["radius"] = float(p["radius"])
                t["area"] = math.pi * t["radius"] ** 2
                t["v"] = None
            else:
                v = np.asarray(p["vertices"], dtype=float)
                t["v"] = v - poly_centroid(v)
                t["area"] = abs(Polygon(v).area)
            if t["q"] > 0:
                self.types.append(t)
        self.A_set = sum(t["area"] * t["q"] for t in self.types)
        self.ub = int(self.L * self.W // self.A_set) if self.A_set > 0 else 0
        self.n_per_set = sum(t["q"] for t in self.types)
        self._orients = {}

    def orients(self, r, mode):
        key = (r, mode)
        if key in self._orients:
            return self._orients[key]
        res = []
        for tid, t in enumerate(self.types):
            lst = []
            if t["v"] is None:
                R = t["radius"]
                w = h = 2 * R
                off = Point(R, R).buffer((R + GAP_HALF) / math.cos(math.pi / 64) + 1e-9,
                                         quad_segs=16)
                if w <= self.L and h <= self.W:
                    lst.append(Orient(tid, 0.0, None, w, h, rasterize(off, w, h, r),
                                      center=(R, R)))
            else:
                for deg in candidate_angles(t["v"], mode):
                    vv = rot_pts(t["v"], deg)
                    vv = vv - vv.min(axis=0)
                    w, h = float(vv[:, 0].max()), float(vv[:, 1].max())
                    if w > self.L or h > self.W:
                        continue
                    off = Polygon(vv).buffer(OFF_POLY, quad_segs=QS)
                    lst.append(Orient(tid, deg, vv, w, h, rasterize(off, w, h, r)))
            res.append(lst)
        self._orients[key] = res
        return res


def grid_dims(prob, r):
    nx = int(math.ceil(prob.L / r)) + 4
    ny = sfft.next_fast_len(int(math.ceil(prob.W / r)) + 4, real=True)
    return nx, ny


def fk_of(o, WX, NY):
    key = (WX, NY)
    fk = o.fk.get(key)
    if fk is None:
        k = np.zeros((WX, NY), dtype=np.float32)
        k[: o.ma, : o.mb] = o.mask
        fk = np.conj(sfft.rfft2(k, workers=1))
        if len(o.fk) > 6:
            o.fk.clear()
        o.fk[key] = fk
    return fk


def ixmax_of(prob, o, r):
    return int(math.floor((prob.L - o.w) / r + 1e-9))


def iymax_of(prob, o, r):
    return int(math.floor((prob.W - o.h) / r + 1e-9))


# ============================================================================ linear BLF
class Packer:
    """Occupancy grid of the whole cloth; Bottom-Left-Fill along x in FFT windows."""

    def __init__(self, prob, r, orients, window_mm=1300.0):
        self.p, self.r, self.orients = prob, r, orients
        self.NX, self.NY = grid_dims(prob, r)
        self.G = np.zeros((self.NX, self.NY), dtype=np.float32)
        maxma = max((o.ma for lst in orients for o in lst), default=1)
        self.WX = min(self.NX, int(window_mm / r) + maxma)
        self.maxcol = 0
        self.placed = []               # (set_no, Orient, ix, iy)
        self.extra_windows = []        # additional window starts (e.g. left-end holes)

    def _search_window(self, c0, WX, olist, best):
        r = self.r
        win = self.G[c0: c0 + WX]
        if win.shape[0] < WX:
            win = np.pad(win, ((0, WX - win.shape[0]), (0, 0)))
        FG = sfft.rfft2(win, workers=1)
        for o in olist:
            hi = min(WX - o.ma, ixmax_of(self.p, o, r) - c0)
            iymax = iymax_of(self.p, o, r)
            if hi < 0 or iymax < 0:
                continue
            if best is not None and (c0 * r + o.w) > best[0][0]:
                continue                          # cannot beat current best x_right
            corr = sfft.irfft2(FG * fk_of(o, WX, self.NY), s=(WX, self.NY), workers=1)
            feas = corr[: hi + 1, : iymax + 1] < 0.5
            cols = np.flatnonzero(feas.any(axis=1))
            found = False
            for sx in cols[:4]:
                ix = c0 + int(sx)
                for iy in np.flatnonzero(feas[sx])[:4]:
                    iy = int(iy)
                    if not np.any(self.G[ix: ix + o.ma, iy: iy + o.mb] * o.mask):
                        key = (round(ix * r + o.w, 6), iy)
                        if best is None or key < best[0]:
                            best = (key, o, ix, iy)
                        found = True
                        break
                if found:
                    break
        return best

    def best_position(self, olist):
        best = None
        for c0, WX in self.extra_windows:
            best = self._search_window(c0, WX, olist, best)
        if best is None:
            maxma = max(o.ma for o in olist)
            c0 = max(0, min(self.maxcol + maxma - self.WX + 1, self.NX - self.WX))
            best = self._search_window(c0, self.WX, olist, best)
        return best

    def add(self, set_no, o, ix, iy):
        self.G[ix: ix + o.ma, iy: iy + o.mb] += o.mask
        self.maxcol = max(self.maxcol, ix + o.ma)
        self.placed.append((set_no, o, ix, iy))

    def remove_last(self, count):
        for _ in range(count):
            set_no, o, ix, iy = self.placed.pop()
            self.G[ix: ix + o.ma, iy: iy + o.mb] -= o.mask
        self.maxcol = max((ix + o.ma for _, o, ix, _ in self.placed), default=0)

    def place_group(self, order, deadline):
        done = 0
        for set_no, tid in order:
            if time.time() > deadline:
                self.remove_last(done)
                return False
            b = self.best_position(self.orients[tid])
            if b is None:
                self.remove_last(done)
                return False
            self.add(set_no, b[1], b[2], b[3])
            done += 1
        return True


# ============================================================================ cylinder
def pack_cylinder(prob, r, orients, order, P, deadline, crit):
    """Pack the pieces of `order` into a cylinder of P columns (wrap in x).
    Returns list of (set_no, Orient, ix, iy) or None."""
    NX, NY = grid_dims(prob, r)
    G = np.zeros((P, NY), dtype=np.float32)
    placed = []
    if crit.startswith("contact"):
        lam = float(crit[7:] or 0.3)
        wall_row = int(math.ceil(prob.W / r)) + 1          # first padded row above the cloth
        Gc = np.zeros_like(G)
        Gc[:, wall_row:] = 1.0                              # walls (bottom wraps to here)
    for set_no, tid in order:
        if time.time() > deadline:
            return None
        FG = sfft.rfft2(G, workers=1)
        if crit.startswith("contact"):
            best = _contact_choice(prob, r, orients[tid], G, Gc, FG, P, NY, lam)
            if best is None:
                return None
            _, o, ix, iy = best
            ci = (np.arange(ix, ix + o.ma)) % P
            G[ci, iy: iy + o.mb] += o.mask
            Gc[ci, iy: iy + o.mb] += o.mask
            placed.append((set_no, o, ix, iy))
            continue
        best = None
        for o in orients[tid]:
            if o.ma > P:
                continue
            iymax = iymax_of(prob, o, r)
            if iymax < 0:
                continue
            if best is not None and crit == "top" and o.h - 1e-9 > best[0][0]:
                continue
            corr = sfft.irfft2(FG * fk_of(o, P, NY), s=(P, NY), workers=1)
            feas = corr[:, : iymax + 1] < 0.5
            rows = np.flatnonzero(feas.any(axis=0))
            found = False
            for iy in rows[:4]:
                iy = int(iy)
                for ix in np.flatnonzero(feas[:, iy])[:4]:
                    ix = int(ix)
                    ci = (np.arange(ix, ix + o.ma)) % P
                    if not np.any(G[ci, iy: iy + o.mb] * o.mask):
                        if crit == "top":
                            key = (round(iy * r + o.h, 6), iy, ix)
                        else:
                            key = (iy, round(o.h, 6), ix)
                        if best is None or key < best[0]:
                            best = (key, o, ix, iy)
                        found = True
                        break
                if found:
                    break
        if best is None:
            return None
        _, o, ix, iy = best
        ci = (np.arange(ix, ix + o.ma)) % P
        G[ci, iy: iy + o.mb] += o.mask
        placed.append((set_no, o, ix, iy))
    return placed


def ring_of(o):
    """Cells around the mask (8-neighbourhood), as a (ma+2, mb+2) array offset by -1."""
    if getattr(o, "_ring", None) is None:
        from scipy.ndimage import binary_dilation
        m = np.pad(o.mask > 0.5, 1)
        ring = binary_dilation(m, structure=np.ones((3, 3), bool)) & ~m
        o._ring = (ring.astype(np.float32), float(ring.sum()))
    return o._ring


def ring_fk(o, WX, NY):
    key = ("ring", WX, NY)
    fk = o.fk.get(key)
    if fk is None:
        ring, _ = ring_of(o)
        k = np.zeros((WX, NY), dtype=np.float32)
        ia = (np.arange(ring.shape[0]) - 1) % WX           # origin offset -1, circular
        ib = (np.arange(ring.shape[1]) - 1) % NY
        np.add.at(k, (ia[:, None], ib[None, :]), ring)
        fk = np.conj(sfft.rfft2(k, workers=1))
        o.fk[key] = fk
    return fk


def _contact_choice(prob, r, olist, G, Gc, FG, P, NY, lam):
    """Touching-perimeter rule: maximise (occupied+wall cells around the piece)/ring size
    minus lam * (top edge / W). Returns (score, o, ix, iy) or None."""
    FGc = sfft.rfft2(Gc, workers=1)
    W = prob.W
    best = None
    for o in olist:
        if o.ma > P:
            continue
        iymax = iymax_of(prob, o, r)
        if iymax < 0:
            continue
        corr = sfft.irfft2(FG * fk_of(o, P, NY), s=(P, NY), workers=1)[:, : iymax + 1]
        feas = corr < 0.5
        if not feas.any():
            continue
        cont = sfft.irfft2(FGc * ring_fk(o, P, NY), s=(P, NY), workers=1)[:, : iymax + 1]
        _, rn = ring_of(o)
        score = cont / rn - lam * (np.arange(iymax + 1) * r + o.h)[None, :] / W
        score = np.where(feas, score, -np.inf)
        for _ in range(4):                       # exact verification of the float FFT
            j = int(np.argmax(score))
            ix, iy = divmod(j, iymax + 1)
            s = float(score[ix, iy])
            if s == -np.inf or (best is not None and s <= best[0]):
                break
            ci = (np.arange(ix, ix + o.ma)) % P
            if not np.any(G[ci, iy: iy + o.mb] * o.mask):
                best = (s, o, ix, iy)
                break
            score[ix, iy] = -np.inf
    return best


def unroll(prob, r, P, placed, k):
    """Choose the seam, then repeat the cylinder layout along the cloth.
    Returns (copies m, list of sheet placements (set_no, o, ix, iy), overhang_cells)."""
    ix = np.array([p[2] for p in placed])
    ma = np.array([p[1].ma for p in placed])
    wmm = np.array([p[1].w for p in placed])
    best = None
    for c in range(P):
        pos = (ix - c) % P
        ext = float(np.max(pos * r + wmm))          # right end of the block in mm
        if best is None or ext < best[0]:
            best = (ext, c)
    ext, c = best
    m = int(math.floor((prob.L - ext) / (P * r) + 1e-9)) + 1 if ext <= prob.L else 0
    out = []
    pos = (ix - c) % P
    for j in range(m):
        for (set_no, o, _, iy), p0 in zip(placed, pos):
            out.append((set_no + j * k, o, int(p0 + j * P), iy))
    over = int(np.max(pos + ma)) - P
    return m, out, over


# ============================================================================ strategy
def make_order(prob, set_nos, rng, noise):
    items = []
    for s in set_nos:
        for tid, t in enumerate(prob.types):
            for _ in range(t["q"]):
                items.append((s, tid))
    keys = {}
    for it in items:
        keys[it] = -prob.types[it[1]]["area"] * (1.0 + noise * rng.standard_normal())
    if noise == 0:
        items.sort(key=lambda it: (-prob.types[it[1]]["area"], it[0], it[1]))
    else:
        items.sort(key=lambda it: keys[it])
    return items


def fill_tail(prob, pk, n_sets, rng, deadline, retries=4, k_try=(1,)):
    """Add complete sets one by one (BLF) until no more fit."""
    while n_sets < prob.ub and time.time() < deadline:
        ok = False
        for attempt in range(retries + 1):
            if time.time() > deadline:
                break
            noise = 0.0 if attempt == 0 else 0.5
            order = make_order(prob, [n_sets + 1], rng, noise)
            if pk.place_group(order, deadline):
                ok = True
                break
        if not ok:
            break
        n_sets += 1
    return n_sets


def run_linear(prob, cfg, rng, deadline):
    orients = prob.orients(cfg["r"], cfg["rot"])
    if any(len(l) == 0 for l in orients):
        return 0, None
    pk = Packer(prob, cfg["r"], orients)
    n_sets, k = 0, cfg["k"]
    while time.time() < deadline and n_sets < prob.ub:
        k = min(k, prob.ub - n_sets)
        order = make_order(prob, range(n_sets + 1, n_sets + k + 1), rng, cfg["noise"])
        if pk.place_group(order, deadline):
            n_sets += k
        elif k > 1:
            k = max(1, k // 2)
        else:
            break
    n_sets = fill_tail(prob, pk, n_sets, rng, deadline, retries=3)
    return n_sets, pk


def run_cylinder(prob, cfg, rng, deadline, log=None):
    r, k = cfg["r"], cfg["k"]
    orients = prob.orients(r, cfg["rot"])
    if any(len(l) == 0 for l in orients):
        return 0, None
    NX, NY = grid_dims(prob, r)
    order = make_order(prob, range(1, k + 1), rng, cfg["noise"])
    ny_cells = int(prob.W / r)
    area_cells = k * prob.A_set / (r * r)
    lo = max(int(area_cells / ny_cells), max(min(o.ma for o in l) for l in orients))
    hi = int(lo / 0.55) + 2
    best = None
    # find a feasible upper bound
    while True:
        if hi >= NX - 4 or time.time() > deadline:
            return 0, None
        pl = pack_cylinder(prob, r, orients, order, hi, deadline, cfg["crit"])
        if pl is not None:
            best = (hi, pl)
            break
        lo, hi = hi, int(hi * 1.3) + 2
    tol = max(1, int(cfg.get("tol_mm", 3.0) / r))
    while hi - lo > tol and time.time() < deadline:
        mid = (lo + hi) // 2
        pl = pack_cylinder(prob, r, orients, order, mid, deadline, cfg["crit"])
        if pl is not None:
            hi, best = mid, (mid, pl)
        else:
            lo = mid
    # descending refinement: try to shrink P further with perturbed orders/criteria
    refine_until = min(deadline, time.time() + cfg.get("refine", 0.0))
    step = max(tol, int(best[0] * 0.02))
    while step >= tol and time.time() < refine_until:
        cand = best[0] - step
        ok = False
        for att in range(cfg.get("tries", 3)):
            if time.time() > refine_until:
                break
            o2 = make_order(prob, range(1, k + 1), rng, float(rng.choice([0.05, 0.1, 0.2, 0.35])))
            crit = cfg["crit"] if att % 2 == 0 else ("bottom" if cfg["crit"] == "top" else "top")
            pl = pack_cylinder(prob, r, orients, o2, cand, refine_until, crit)
            if pl is not None:
                best, ok = (cand, pl), True
                break
        if not ok:
            step //= 2
    P, pl = best
    m, sheet_pl, over = unroll(prob, r, P, pl, k)
    if log:
        log(f"    cyl P={P*r:.0f}mm ({P*r/k:.0f}/set) copies={m} -> {m*k} sets, overhang={over*r:.0f}mm")
    if m == 0:
        return 0, None
    pk = Packer(prob, r, orients)
    for set_no, o, ix, iy in sheet_pl:
        pk.add(set_no, o, ix, iy)
    assert pk.G.max() <= 1.0 + 1e-6, "tiling overlap"
    # also search the holes left at the cloth's left end by the missing previous copy
    maxma = max(o.ma for l in orients for o in l)
    if over > 0:
        pk.extra_windows = [(0, min(pk.NX, over + 2 * maxma))]
    n_sets = fill_tail(prob, pk, m * k, rng, deadline, retries=cfg.get("tail_retries", 4))
    return n_sets, pk


JITTER_STEP = 2.5e-10    # rad per piece index (see to_output)
JITTER_MIN_MOVE = 6e-5   # mm; jitter angle >= this / piece diameter (see to_output)
EDGE_MARGIN = 2e-4      # mm kept from the cloth border after jitter (see to_output)


def to_output(prob, pk, jitter=True):
    """Exact output coordinates. With jitter, piece k is additionally rotated by
    6e-5/diam + (k+1) * 2.5e-10 rad about its bbox centre (vertex moves <= 3e-5 mm +
    ~9e-5 mm for 1200 pieces, far below the 0.001 mm safety margin) and kept
    EDGE_MARGIN inside the cloth. This makes edges of different pieces never exactly parallel, which
    avoids a false 'gap < 1 mm' alarm of the contest website's float checker (its segment
    test treats parallel segments with overlapping bounding boxes as intersecting)."""
    r = pk.r
    pl = []
    for k, (set_no, o, ix, iy) in enumerate(sorted(pk.placed, key=lambda t: t[0])):
        t = prob.types[o.tid]
        if o.verts is None:
            pl.append({"set_id": int(set_no), "piece_id": t["id"],
                       "center": [ix * r + o.center[0], iy * r + o.center[1]]})
        else:
            v = o.verts + np.array([ix * r, iy * r])
            if jitter:
                # base part: the website's importer first tries exact 0/90/180/270 deg and
                # keeps that if every vertex matches within 1e-5 mm (which would undo the
                # jitter), so make the farthest vertex move >= ~3e-5 mm: a >= 6e-5 / diam.
                diam = float(np.hypot(*(v.max(axis=0) - v.min(axis=0))))
                a = JITTER_MIN_MOVE / max(diam, 1.0) + (k + 1) * JITTER_STEP
                c0 = (v.min(axis=0) + v.max(axis=0)) / 2.0
                d = v - c0
                ca, sa = math.cos(a), math.sin(a)
                v = c0 + np.column_stack([ca * d[:, 0] - sa * d[:, 1], sa * d[:, 0] + ca * d[:, 1]])
                # keep EDGE_MARGIN away from the cloth border: the website has no tolerance
                # for "inside", and on import it snaps rotations within ~1e-5 deg of a right
                # angle back to exactly 90k deg, which undoes the jitter and moves vertices
                # by up to angle*R (<= ~1.2e-4 mm). Margin + jitter move < 0.001 mm safety.
                lo, hi = v.min(axis=0), v.max(axis=0)
                shift = (np.maximum(0.0, EDGE_MARGIN - lo)
                         - np.maximum(0.0, hi - (np.array([prob.L, prob.W]) - EDGE_MARGIN)))
                v = v + shift
            pl.append({"set_id": int(set_no), "piece_id": t["id"],
                       "vertices": [[float(x), float(y)] for x, y in v]})
    # renumber sets 1..n
    ids = sorted({p["set_id"] for p in pl})
    ren = {s: i + 1 for i, s in enumerate(ids)}
    for p in pl:
        p["set_id"] = ren[p["set_id"]]
    return {"placements": pl}


def drop_bad_sets(inp, out):
    """Exact validation; remove every set that takes part in a violation."""
    for _ in range(10):
        res = validate(inp, out, max_errors=10 ** 6)
        if res["valid"]:
            return out, res
        bad = set()
        pls = out["placements"]
        for e in res["errors"]:
            for tok in e.replace(",", " ").replace("(", " ").split():
                if tok.startswith("#") and tok[1:].isdigit():
                    i = int(tok[1:])
                    if i < len(pls):
                        bad.add(pls[i]["set_id"])
            if e.startswith("set "):
                bad.add(int(e.split()[1].rstrip(":")))
        if not bad:
            break
        keep = [p for p in pls if p["set_id"] not in bad]
        ids = sorted({p["set_id"] for p in keep})
        ren = {s: i + 1 for i, s in enumerate(ids)}
        out = {"placements": [dict(p, set_id=ren[p["set_id"]]) for p in keep]}
    empty = {"placements": []}
    return empty, validate(inp, empty)


def drop_site_flagged_sets(inp, out, log=None):
    """Right-angle mode only: also remove sets the contest website's float gap test would
    flag (site_check.py emulation), then re-validate exactly."""
    try:
        from site_check import site_check
    except ImportError:
        return out, validate(inp, out)
    bad = site_check(out)
    if log:
        log(f"  website-emulated flags: {len(bad)}")
    if not bad:
        return out, validate(inp, out)
    pls = out["placements"]
    drop = {pls[i]["set_id"] for i, _, _ in bad} | {pls[j]["set_id"] for _, j, _ in bad}
    keep = [p for p in pls if p["set_id"] not in drop]
    ids = sorted({p["set_id"] for p in keep})
    ren = {s: i + 1 for i, s in enumerate(ids)}
    out = {"placements": [dict(p, set_id=ren[p["set_id"]]) for p in keep]}
    return out, validate(inp, out)


SCHEDULE = [
    ("lin", dict(r=5.0, k=2, rot="std", noise=0.0)),
    ("cyl", dict(r=3.0, k=2, rot="rich", noise=0.0, crit="contact1.0", refine=4)),
    ("cyl", dict(r=3.0, k=2, rot="rich", noise=0.0, crit="top", refine=4)),
    ("cyl", dict(r=3.0, k=2, rot="rich", noise=0.0, crit="contact0.3", refine=4)),
    ("cyl", dict(r=3.0, k=1, rot="rich", noise=0.0, crit="contact1.0", refine=4)),
    ("cyl", dict(r=3.0, k=2, rot="std", noise=0.0, crit="contact2.0", refine=4)),
    ("cyl", dict(r=3.0, k=3, rot="rich", noise=0.0, crit="contact1.0", refine=4)),
    ("cyl", dict(r=2.5, k=2, rot="rich", noise=0.0, crit="contact1.0", refine=4)),
]


def random_cfg(rng):
    return "cyl", dict(r=float(rng.choice([2.5, 3.0, 3.0, 3.5])),
                       k=int(rng.choice([1, 2, 2, 2, 3])),
                       rot=str(rng.choice(["std", "rich", "rich"])),
                       noise=float(rng.choice([0.0, 0.05, 0.1, 0.2])),
                       crit=str(rng.choice(["top", "bottom", "contact0.3", "contact1.0",
                                            "contact1.0", "contact2.0"])),
                       refine=float(rng.choice([2.0, 5.0])))


def run_task(prob, kind, cfg, seed, stop, log=None):
    rng = np.random.default_rng(seed)
    if kind == "lin":
        n, pk = run_linear(prob, cfg, rng, stop)
    else:
        n, pk = run_cylinder(prob, cfg, rng, stop, log)
    # right-angle mode keeps exact right angles (website importer); otherwise jitter
    jitter = cfg.get("rot") != "right"
    return n, (to_output(prob, pk, jitter) if pk is not None and n > 0 else None)


_WPROB = None


def _winit(inp):
    global _WPROB
    _WPROB = Problem(inp)


def _wrun(kind, cfg, seed, stop):
    ts = time.time()
    if time.time() > stop:
        return 0, kind, cfg, None, 0.0
    if "budget" in cfg:                      # anytime variants may get a private deadline
        stop = min(stop, ts + cfg["budget"])
    n, out = run_task(_WPROB, kind, cfg, seed, stop)
    return n, kind, cfg, out, time.time() - ts


def solve(inp, time_limit=100.0, seed=0, verbose=False, workers=None, right_angles=False):
    t0 = time.time()
    prob = Problem(inp)
    rng = np.random.default_rng(seed)
    log = (lambda s: print(s, file=sys.stderr, flush=True)) if verbose else None
    if prob.ub == 0 or not prob.types:
        return {"placements": []}
    # workers stop at `stop`; results are collected until `collect_end`; the rest of the
    # budget is for exact validation + writing (~1 s for 1000 pieces)
    stop = t0 + time_limit - max(5.0, 0.1 * time_limit)
    collect_end = t0 + time_limit - max(2.5, 0.04 * time_limit)
    results = []          # (n, out)
    if workers is None:
        workers = max(1, min(os.cpu_count() or 1, 8))
    task_list = list(SCHEDULE) + [random_cfg(rng) for _ in range(10000)]
    if right_angles:
        task_list = [(k, dict(c, rot="right")) for k, c in task_list]
    tasks = iter(task_list)

    def best_n():
        return max((n for n, _ in results), default=0)

    def report(n, kind, cfg, dt):
        if log:
            log(f"  {kind} {cfg} -> n={n} ({dt:.1f}s, total {time.time()-t0:.1f}s)")

    if workers <= 1:
        while time.time() < stop and best_n() < prob.ub:
            nxt = next(tasks, None)
            if nxt is None:
                break
            kind, cfg = nxt
            ts = time.time()
            try:
                n, out = run_task(prob, kind, cfg, int(rng.integers(1 << 30)), stop, log)
            except Exception as e:             # a failed variant never kills the run
                if log:
                    log(f"  variant error: {e!r}")
                continue
            report(n, kind, cfg, time.time() - ts)
            if out is not None:
                results.append((n, out))
    else:
        import multiprocessing as mp
        try:
            pool = mp.get_context("spawn").Pool(workers, initializer=_winit, initargs=(inp,))
        except Exception as e:     # restricted sandbox / broken pool: fall back to one worker
            if log:
                log(f"  pool unavailable ({e!r}); falling back to a single worker")
            return solve(inp, max(0.0, time_limit - (time.time() - t0)), seed, verbose, 1,
                         right_angles)
        try:
            pending = []
            while True:
                now = time.time()
                if now > stop - 1.0 or best_n() >= prob.ub:
                    break
                while len(pending) < workers:
                    kind, cfg = next(tasks)
                    if kind == "lin":
                        cfg = dict(cfg, budget=0.3 * time_limit)
                    pending.append(pool.apply_async(
                        _wrun, (kind, cfg, int(rng.integers(1 << 30)), stop)))
                still = []
                for a in pending:
                    if a.ready():
                        try:
                            n, kind, cfg, out, dt = a.get()
                        except Exception as e:     # a failed variant never kills the run
                            if log:
                                log(f"  variant error: {e!r}")
                            continue
                        report(n, kind, cfg, dt)
                        if out is not None:
                            results.append((n, out))
                    else:
                        still.append(a)
                pending = still
                time.sleep(0.05)
            # collect whatever finishes right at the deadline
            for a in pending:
                try:
                    n, kind, cfg, out, dt = a.get(timeout=max(0.01, collect_end - time.time()))
                    report(n, kind, cfg, dt)
                    if out is not None:
                        results.append((n, out))
                except Exception:
                    pass
        finally:
            pool.terminate()

    # best first; exact validation; fall back to the next layout if one fails
    results.sort(key=lambda t: -t[0])
    for n, out in results[:5]:
        out2, res = drop_bad_sets(inp, out)
        if right_angles and res["valid"]:
            out2, res = drop_site_flagged_sets(inp, out2, log)
        if log:
            log(f"best n={res['n']} (raw {n}) ub={prob.ub} valid={res['valid']} "
                f"time={time.time()-t0:.1f}s")
        if res["valid"] and res["n"] > 0:
            return out2
    return {"placements": []}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--time", type=float, default=100.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--right-angles", action="store_true",
                    help="only 0/90/180/270 deg rotations (what the website importer accepts)")
    a = ap.parse_args()
    inp = json.load(open(a.input, encoding="utf-8"))
    try:
        out = solve(inp, a.time, a.seed, a.verbose, a.workers, a.right_angles)
    except Exception:          # empty placements is a valid output; never leave no file
        import traceback
        traceback.print_exc()
        out = {"placements": []}
    with open(a.output, "w", encoding="utf-8") as f:
        # json writes floats with repr() = shortest round-trip form (full double precision)
        json.dump(out, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
