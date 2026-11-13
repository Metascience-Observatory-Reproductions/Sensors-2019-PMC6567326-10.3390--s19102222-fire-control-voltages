"""Regenerate the cells of Table 7 of PMC6567326 (Sensors 2019, 19, 2222) that a seeded
random-number generator reproduces, and compare them with the published values.

NumPy only. Run:  python replay.py   (writes compare.csv; exits non-zero on any mismatch)

The stream is MATLAB's default one (Mersenne Twister, seed 5489), i.e. np.random.RandomState(5489).
Every claimed cell is  trunc(100 * (lo + (hi - lo) * u[p])) / 100  for one draw u[p] of that stream,
where trunc is rounding toward zero (MATLAB fix); lo and hi are fixed per column and p is a stream
position (0-based). A SEGMENT is a run of consecutive table rows read from consecutive stream
positions, ascending (step +1) or descending (step -1).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# column -> (lo, hi) of the uniform draw
RANGE = {
    "c2": (-17.5, -13.5), "c3": (-7.8, -7.5), "c4": (-17.5, -13.5),
    "c6": (20.4, 23.6), "c7": (20.4, 23.6),
    "c10": (23.4, 28.6), "c11": (23.4, 28.6), "c12": (23.4, 28.6), "c13": (23.4, 28.6),
}
# (column, first table row, last table row, stream position of the first row, step)
SEGMENTS = [
    ("c2", 4, 11, 1200, +1), ("c2", 12, 20, 1206, +1),
    ("c3", 4, 9, 1226, +1), ("c3", 10, 14, 1225, -1),
    ("c4", 4, 9, 1247, -1), ("c4", 11, 13, 1238, -1), ("c4", 15, 17, 1234, -1),
    ("c6", 7, 10, 1423, +1), ("c6", 11, 20, 1425, +1),
    ("c7", 4, 12, 1459, -1), ("c7", 14, 17, 1449, -1),
    ("c10", 6, 18, 1357, -1),
    ("c11", 4, 20, 1320, +1),
    ("c12", 4, 10, 1300, +1), ("c12", 11, 19, 1304, +1),
    ("c13", 4, 12, 1280, +1), ("c13", 13, 19, 1293, +1),
]
# Cells inside a segment that do NOT equal their draw. They are not claimed; they are listed.
NOT_REPRODUCED = {("c11", 19), ("c12", 12)}

with open(HERE / "table7_raw_voltages.csv", newline="", encoding="utf-8") as f:
    table = list(csv.reader(f))
header = table[0]
col_index = {h: i for i, h in enumerate(header)}
pub = {c: [float(r[col_index[c]]) for r in table[1:]] for c in RANGE}   # 20 rows
rowname = [r[0] for r in table[1:]]

u = np.random.RandomState(5489).random_sample(1500)    # MATLAB: rng('default'); rand(1500,1)

cell = {}   # (col, row) -> (position, generated)
for col, r0, r1, p0, step in SEGMENTS:
    lo, hi = RANGE[col]
    for r in range(r0, r1 + 1):
        p = p0 + step * (r - r0)
        cell[(col, r)] = (p, float(lo + (hi - lo) * u[p]))

claimed = ok = 0
bad = []
for (col, r), (p, g) in cell.items():
    if (col, r) in NOT_REPRODUCED:
        continue
    claimed += 1
    if int(np.trunc(g * 100)) == round(pub[col][r - 1] * 100):
        ok += 1
    else:
        bad.append((col, r, pub[col][r - 1], g))

cols = list(RANGE)


def main():
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        head = ["U"]
        for c in cols:
            head += [f"{c}_published", f"{c}_generated", f"{c}_diff", f"{c}_stream_position"]
        w.writerow(head)
        for r in range(1, 21):
            line = [rowname[r - 1]]
            for c in cols:
                if (c, r) in cell:
                    p, g = cell[(c, r)]
                    d = pub[c][r - 1] - g
                    line += [table[r][col_index[c]], repr(g), "0" if d == 0 else f"{d:.2e}", p]
                else:
                    line += [table[r][col_index[c]], "", "", ""]
            w.writerow(line)

    for c in cols:
        segs = [s for s in SEGMENTS if s[0] == c]
        n = sum(1 for k in cell if k[0] == c and k not in NOT_REPRODUCED)
        k = sum(1 for k2 in cell if k2[0] == c and k2 not in NOT_REPRODUCED
                and int(np.trunc(cell[k2][1] * 100)) == round(pub[c][k2[1] - 1] * 100))
        print(f"{c:>3}: {k} of {n} cells reproduced in {len(segs)} segment(s)")
    for col, r in sorted(NOT_REPRODUCED):
        p, g = cell[(col, r)]
        print(f"not reproduced: {col} {rowname[r-1]} published {pub[col][r-1]} vs draw {p} = {g:.4f}")
    print(f"\n{ok} of {claimed} claimed cells reproduced ({len(NOT_REPRODUCED)} cells inside the segments listed above do not match).")
    sys.exit(0 if ok == claimed else 1)


if __name__ == "__main__":
    main()
