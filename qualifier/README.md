# Nesting solver: how the pieces are arranged

IT Hackathon 2026 (HCMIU): 2D irregular nesting of pattern pieces on a 6000 x 1500 mm cloth.

## Bắt đầu nhanh (Quickstart, vòng loại)

Cài đặt: `pip install -r requirements.txt` (numpy, scipy, shapely>=2.1; matplotlib chỉ để vẽ).
Chạy được từ bất kỳ thư mục nào; kết quả mới ghi vào `runs/` (bị gitignore). Thư mục `out/` là kết quả gốc của nhóm, không bị sửa.

```
python run.py solve INPUT.json [OUTPUT.json] [--time 100] [--seed 0] [--workers N] [--verbose]
python run.py check INPUT.json OUTPUT.json      # kiểm tra chính xác; exit 0 = hợp lệ, 1 = không hợp lệ
python run.py test                              # test hồi quy nhanh (~10 s) + 27 test validator
python run.py bench --limit 10 --time 20 --timeout 40 --workers 2 --out runs/cmp
python run.py render INPUT.json OUTPUT.json [out.png]   # vẽ PNG (headless)
```

* `--time` nên >= 12 s (solver dừng worker ở khoảng 90% ngân sách). Mặc định 100 s (< 2 phút).
* `bench`: so sánh baseline (`evaluation/baseline.py`) và solver trên cùng file/seed, có timeout từng file, CPU
  giới hạn bởi `--workers`; in wall, n, WA = L*W - n*A_set, valid; kết quả sai/timeout tính n=0, WA = L*W;
  ghi `compare.csv`. Dữ liệu: `$ITH_TRAIN`, hoặc `--train DIR`, mặc định `../data/train`.
* Quy tắc kiểm tra (`submission/validator.py`): chỉ xoay + tịnh tiến (không lật), khoảng cách đúng >= 1 mm giữa
  mọi cặp (đa giác và hình tròn), chạm biên vải được, sai số 1e-6 mm, đủ/thiếu/thừa mảnh đều không hợp lệ,
  `placements` rỗng hợp lệ (n=0).
* Mã vòng loại: `submission/`, `evaluation/`, `tests/`. Mã vòng chung kết (sau này): `final/`.

Chi tiết thuật toán bằng tiếng Anh ở bên dưới. `run.py` chỉ gọi các script; gọi trực tiếp vẫn được.

## 1. Idea in one paragraph

All sets are identical, so the cloth is filled with a **repeating pattern**. A small
block of `k` complete sets (usually k = 2) is packed as tightly as possible into a
vertical **band of width P** that wraps around in x, like the surface of a cylinder.
Because the band wraps, the block fits against its own copy. Copies of the block are then laid
side by side along the 6000 mm length, each moved by exactly P, with no conflict.
The space left at the two ends of the cloth is filled with **extra complete sets**
by Bottom-Left-Fill. Many variants run in parallel, and the layout with the most
complete sets wins. It is checked with exact vector geometry before it is written.

```
 y=1500 +--------------------------------------------------------------+
        | block | block | block | block | ... | block | tail sets    |
        |  k=2  |  k=2  |  k=2  |  k=2  |     |  k=2  | (BLF)        |
 y=0    +--------------------------------------------------------------+
         <--P--> <--P--> <--P-->                         x=6000
```

## 2. Safety gap: how a 1 mm gap is guaranteed

* Each polygon is offset outwards by 0.5005 mm (Shapely `buffer`, round joins with
  the arc chords pushed outside the true circle). Two offset pieces that do not overlap
  are therefore >= 1.001 mm apart. This is the "offset by 0.5 mm, then only forbid overlap"
  trick, with a 0.001 mm safety margin.
* The offset piece is drawn on a grid of r mm cells (r = 2.5 to 5 mm). The drawing is
  **conservative**: a cell is marked if its closed square touches the offset piece.
  It is computed exactly as "cell centre inside the Minkowski sum of the piece and the
  cell square".
* A piece is only placed with its bounding-box corner on a grid point. If the marked
  cells of two pieces do not overlap, the offset pieces cannot overlap either, so the
  real gap is always >= 1.001 mm. The cloth edge is checked with the exact piece
  (touching the edge is allowed; the gap rule does not apply to the edge).
* Output coordinates are exact rotations + translations of the input vertices, in the
  same vertex order, with no flip. They are printed at full double precision.

## 3. Rotations tried

For each piece type: 0/90/180/270 deg, plus the angle that lines up its minimum-area
bounding rectangle with the axes (x 4). The "rich" set also adds the angles that make the
2 longest edges parallel to the x axis (x 4). A "15" set (all multiples of 15 deg) exists
but is slow and is not used by default. Circles have one orientation and output only their
centre.

## 4. Finding a position for one piece (FFT search)

The cloth (or the band) is an occupancy grid G. For a piece mask K, a 2D FFT
correlation `corr = IFFT(FFT(G) * conj(FFT(K)))` gives, **for every grid position at
once**, how many occupied cells the piece would cover. `corr == 0` means the position
is free. The chosen position is checked again cell by cell (the float32 FFT is only used
to find candidates). In the band, the FFT wrap-around in x is exactly the cylinder,
so no special case is needed.

Placement rules (selection criterion):

| rule | used in | how the position is chosen |
|---|---|---|
| `top` | band | lowest top edge (y + height), then lowest y |
| `bottom` | band | lowest y |
| `contactλ` | band | **touching perimeter**: a second FFT counts the occupied or wall cells in a 1-cell ring around the piece; score = contact / ring size − λ · top / W, highest score wins |
| linear BLF | whole cloth, tail | smallest right edge x + width, then lowest y (Bottom-Left-Fill along the length) |

Pieces are placed largest area first. A random noise on the order is used in some variants.

## 5. Periodic block (cylinder packing)

1. Make the piece list of k sets, sorted by area (largest first).
2. Binary search on the band width P (in cells): the lower bound is k · A_set / W
   (100 % density), and the first feasible width is found by growing P. "Feasible" means
   every piece of the k sets fits in the band of width P and height W.
3. Refinement: try P − step with perturbed orders and the other rule. Keep P if it works,
   otherwise halve the step.
4. Unroll: choose the seam (cut position) that makes the block stick out the least
   on the right. The number of copies m is the largest m with
   (m − 1) · P + block extent <= L.
   Result: m · k complete sets.

## 6. Tail: extra sets at the ends

The tiled block leaves free space at the right end of the cloth, and some holes at the
left end where the "previous copy" is missing. Complete sets are then added one by one with
Bottom-Left-Fill into those two windows. It is all-or-nothing per set: if any piece does not
fit, the whole set is removed. Each set gets a few tries with different piece orders.

## 7. Anytime search and parallel portfolio

* One process per CPU core (`multiprocessing`). Each process runs one variant, then
  takes the next one. A variant is (method, grid size r, k, rotation set, rule, order
  noise, refinement time).
* The first variant is a fast plain BLF of the whole cloth (r = 5 mm). It gives a valid
  answer within a few seconds. Then come a fixed list of strong band variants, then random
  variants until the time budget runs out.
* The run stops early when n reaches the upper bound floor(L·W / A_set).
* Time budget: workers stop at about 90 % of `--time`, results are collected until about
  96 %, and the rest is for the exact check and writing the file. The default `--time 100`
  stays well below the 2-minute limit.

## 8. Final check (exact vector geometry)

`validator.py` follows the checker description in the statement. It fits the best
rotation + translation to each submitted piece (vertex mean + complex-number rotation)
and allows a deviation <= 1e-6 mm. It then checks the cloth limits, the gap >= 1 − 1e-6 mm
for every pair (Shapely/GEOS distances, STRtree for candidate pairs) and complete sets.
`solve.py` runs it on the best layout. Every set involved in a violation is removed and the
layout is checked again, so only verified complete sets are written. In normal operation
nothing is removed, because the grid is conservative.

## 8b. Website checker: differences found (see docs/WEB_CHECK.md)

* The website's layout importer recognises a piece from its `vertices` only at
  0/90/180/270 deg (tolerance 1e-5). For other angles it needs extra fields
  `rotation`, `x`, `y`. The statement allows any angle. `make_web_output.py` writes a
  web-only copy with those fields, to view and check our layouts on the site.
* The website's float gap test treats exactly parallel segments with overlapping bounding
  boxes as intersecting, so it can flag pieces that are > 1 mm apart.
  `site_check.py` emulates this test. `solve.py` therefore turns piece k by
  6e-5/diameter + (k+1) · 2.5e-10 rad about its bbox centre (vertex moves ≈ 3e-5 mm
  + < 1e-4 mm), so no two edges are exactly parallel. The base part is needed because the
  site's importer snaps a piece back to an exact right angle when all vertices match it
  within 1e-5 mm, which would undo a smaller jitter.
* The website tests "inside the cloth" with no tolerance, so after the jitter every piece
  is kept 2e-4 mm away from the cloth edge (`EDGE_MARGIN`).
* All moves together stay < 0.001 mm (the safety part of the 1.001 mm gap), and the final
  exact validation checks the jittered coordinates anyway.
* `--right-angles` uses only 0/90/180/270 deg (vertices importable by the website as they
  are). In that mode, sets that `site_check.py` would flag are also removed.

## 9. Rules kept

* Only rotation + translation; same vertex count and order; no flip, no scaling.
* No network access while running; no detection of tests by file name, hash or size.
  Everything is computed from the input JSON.

## 10. Known weaknesses

* The grid (2.5 to 5 mm) wastes about 1 to 3 mm per contact. Pieces are never squeezed to
  the exact 1.001 mm gap.
* The greedy fill gives very different results for small changes (order, rule, P).
  The portfolio hides this but does not solve it. A real local search (swap order /
  rotation and keep the change if P gets smaller) would be the next step.
* The tail sets use a simple BLF. The last part of the cloth is often under-used.
* Only a few rotation angles are used, not free rotation.

## Files

`submission/` holds the files that are handed in; `evaluation/` holds the pipeline,
benchmarks, tests and helper tools. Evaluation scripts import from `submission/` by path,
so they can be run from any folder.

| file | purpose |
|---|---|
| `run.py` | one entry point: setup, solve, check, test, pipeline, bench, render, baseline |
| `submission/solve.py` | the solver |
| `submission/validator.py` | exact checker (written from the statement rules) |
| `submission/site_check.py` | emulation of the website's float gap test (used by `solve.py`) |
| `evaluation/pipeline.py` | JSON -> solve.py -> validator.py -> log + `summary.csv` |
| `evaluation/test_validator.py` | 27 unit tests: statement example, gap 0.999/1.000, outside, missing piece, flip, shifted order, ... |
| `evaluation/baseline.py` | baseline: bounding-box shelf packing (team notes, section 4) |
| `evaluation/run_bench.py` | runs a solver on N train files, validates every output, writes `summary.csv` |
| `evaluation/render.py` | draws a layout to PNG |
| `evaluation/tools/exp_crit.py` | experiment that compares placement rules |
| `evaluation/tools/make_web_output.py`, `evaluation/tools/make_web_tests.py` | web-only output copy and website cross-check cases |
| `docs/WEB_CHECK.md` | differences found in the website checker |
| `logs/` | earlier benchmark logs |
| `data/repo/` | train data downloaded from github.com/miqua2308/ITHackathon |
# Garment-Pattern-Nesting
