"""Unit tests for validator.py (cases from the statement + deliberate errors).
Run:  python test_validator.py
"""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from submission.validator import validate  # noqa: E402

EX_IN = {"L": 6000, "W": 1500, "pieces": [
    {"id": "R1", "quantity": 2, "vertices": [[0, 0], [60, 0], [60, 80], [0, 80]]},
    {"id": "C1", "quantity": 1, "radius": 50}]}

EX_OUT_2 = {"placements": [
    {"set_id": 1, "piece_id": "R1", "vertices": [[0, 0], [60, 0], [60, 80], [0, 80]]},
    {"set_id": 1, "piece_id": "R1", "vertices": [[180, 0], [180, 60], [100, 60], [100, 0]]},
    {"set_id": 1, "piece_id": "C1", "center": [260, 50]},
    {"set_id": 2, "piece_id": "R1", "vertices": [[400, 0], [460, 0], [460, 80], [400, 80]]},
    {"set_id": 2, "piece_id": "R1", "vertices": [[580, 0], [580, 60], [500, 60], [500, 0]]},
    {"set_id": 2, "piece_id": "C1", "center": [660, 50]}]}

SQ_IN = {"L": 6000, "W": 1500, "pieces": [
    {"id": "S", "quantity": 2, "vertices": [[0, 0], [100, 0], [100, 100], [0, 100]]}]}

L_IN = {"L": 6000, "W": 1500, "pieces": [
    {"id": "L", "quantity": 1, "vertices": [[0, 0], [300, 0], [300, 100], [100, 100], [100, 300], [0, 300]]},
    {"id": "s", "quantity": 1, "vertices": [[0, 0], [50, 0], [50, 50], [0, 50]]}]}

ASYM_IN = {"L": 6000, "W": 1500, "pieces": [
    {"id": "T", "quantity": 1, "vertices": [[0, 0], [100, 0], [30, 50]]}]}


def two_squares(gap):
    return {"placements": [
        {"set_id": 1, "piece_id": "S", "vertices": [[0, 0], [100, 0], [100, 100], [0, 100]]},
        {"set_id": 1, "piece_id": "S",
         "vertices": [[100 + gap, 0], [200 + gap, 0], [200 + gap, 100], [100 + gap, 100]]}]}


def rot(v, th, t):
    c, s = math.cos(th), math.sin(th)
    return [[c * x - s * y + t[0], s * x + c * y + t[1]] for x, y in v]


CASES = []


def case(name, inp, out, valid, n=None):
    CASES.append((name, inp, out, valid, n))


case("statement example n=2", EX_IN, EX_OUT_2, True, 2)
case("statement example n=1", EX_IN, {"placements": EX_OUT_2["placements"][:3]}, True, 1)
case("empty placements", EX_IN, {"placements": []}, True, 0)
case("gap 1.000 exactly", SQ_IN, two_squares(1.0), True, 1)
case("gap 0.9999995 (within eps)", SQ_IN, two_squares(0.9999995), True, 1)
case("gap 0.999", SQ_IN, two_squares(0.999), False)
case("touching (gap 0)", SQ_IN, two_squares(0.0), False)
case("overlap", SQ_IN, two_squares(-10), False)

o = copy.deepcopy(EX_OUT_2)
for p in o["placements"]:
    if p["set_id"] == 2:
        if "vertices" in p:
            p["vertices"] = [[x + 5600, y] for x, y in p["vertices"]]
        else:
            p["center"][0] += 5600
case("piece outside cloth (x > L)", EX_IN, o, False)

o = copy.deepcopy(EX_OUT_2)
o["placements"][2]["center"] = [49.5, 750]
o["placements"][0]["vertices"] = [[x + 200, y + 200] for x, y in o["placements"][0]["vertices"]]
case("circle crosses left edge", EX_IN, o, False)
o = copy.deepcopy(EX_OUT_2)
o["placements"][2]["center"] = [50, 1450]
o["placements"][5]["center"] = [5950, 750]
case("circle touching edges", EX_IN, o, True, 2)

o = copy.deepcopy(EX_OUT_2)
o["placements"][0]["vertices"] = [[x, y - 0.01] for x, y in o["placements"][0]["vertices"]]
case("polygon 0.01 below y=0", EX_IN, o, False)

o = copy.deepcopy(EX_OUT_2)
del o["placements"][4]
case("missing piece in set 2", EX_IN, o, False)

o = copy.deepcopy(EX_OUT_2)
o["placements"].append({"set_id": 2, "piece_id": "C1", "center": [900, 50]})
case("extra piece in set 2", EX_IN, o, False)

o = copy.deepcopy(EX_OUT_2)
o["placements"][0]["vertices"] = o["placements"][0]["vertices"][:3]
case("missing vertex", EX_IN, o, False)

T = ASYM_IN["pieces"][0]["vertices"]
case("asym triangle rotated 37 deg", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": rot(T, math.radians(37), (500, 500))}]}, True, 1)
case("mirrored vertices (flip)", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": [[-x + 500, y + 500] for x, y in T]}]}, False)
case("mirrored + reversed order", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": [[-x + 500, y + 500] for x, y in T][::-1]}]}, False)
case("shifted vertex order", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": [[x + 500, y + 500] for x, y in T[1:] + T[:1]]}]}, False)
case("scaled 1.001", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": [[1.001 * x + 500, 1.001 * y + 500] for x, y in T]}]}, False)
case("rounding noise 4e-7", ASYM_IN,
     {"placements": [{"set_id": 1, "piece_id": "T", "vertices": [[x + 500 + 4e-7, y + 500 - 4e-7] for x, y in T]}]}, True, 1)

case("small square inside L notch, gap 1", L_IN, {"placements": [
    {"set_id": 1, "piece_id": "L", "vertices": L_IN["pieces"][0]["vertices"]},
    {"set_id": 1, "piece_id": "s", "vertices": [[101, 101], [151, 101], [151, 151], [101, 151]]}]}, True, 1)
case("small square inside L notch, gap 0.5", L_IN, {"placements": [
    {"set_id": 1, "piece_id": "L", "vertices": L_IN["pieces"][0]["vertices"]},
    {"set_id": 1, "piece_id": "s", "vertices": [[100.5, 101], [150.5, 101], [150.5, 151], [100.5, 151]]}]}, False)
case("piece nested inside another", L_IN, {"placements": [
    {"set_id": 1, "piece_id": "L", "vertices": L_IN["pieces"][0]["vertices"]},
    {"set_id": 1, "piece_id": "s", "vertices": [[10, 10], [60, 10], [60, 60], [10, 60]]}]}, False)
case("circle-circle gap 0.999", EX_IN, {"placements": [
    {"set_id": 1, "piece_id": "R1", "vertices": [[0, 0], [60, 0], [60, 80], [0, 80]]},
    {"set_id": 1, "piece_id": "R1", "vertices": [[100, 0], [160, 0], [160, 80], [100, 80]]},
    {"set_id": 1, "piece_id": "C1", "center": [300, 500]},
    {"set_id": 2, "piece_id": "R1", "vertices": [[1000, 0], [1060, 0], [1060, 80], [1000, 80]]},
    {"set_id": 2, "piece_id": "R1", "vertices": [[1100, 0], [1160, 0], [1160, 80], [1100, 80]]},
    {"set_id": 2, "piece_id": "C1", "center": [400.999, 500]}]}, False)
case("unknown piece id", EX_IN, {"placements": [{"set_id": 1, "piece_id": "X", "center": [500, 500]}]}, False)
case("non-integer set_id", EX_IN, {"placements": [
    dict(p, set_id="1") for p in EX_OUT_2["placements"][:3]]}, False)


def main():
    fails = 0
    for name, inp, out, valid, n in CASES:
        r = validate(inp, out)
        ok = r["valid"] == valid and (n is None or r["n"] == n)
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:40s} valid={r['valid']!s:5} n={r['n']}"
              + ("" if r["valid"] else f"  [{r['errors'][0][:70]}]"))
    print(f"\n{len(CASES) - fails}/{len(CASES)} passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
