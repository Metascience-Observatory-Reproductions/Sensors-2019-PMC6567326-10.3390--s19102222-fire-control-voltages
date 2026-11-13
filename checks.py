"""Consistency checks on Table 7 of PMC6567326 that need no generator beyond the replayed one.

1. Printing rule: truncation toward zero vs rounding, over the claimed cells.
2. The generating ranges against the discretisation limits of Table 8.
3. Draws used twice within a column (repeated values).
4. Unclaimed cells that equal a draw next to a claimed segment, against the number expected by chance.
5. Table 9 ("Discretized decision table") recomputed from Table 7 with the limits of Table 8.
6. The approximation qualities quoted in the text, recomputed from Table 9.
7. Other irregular cells of Table 7.

Run:  python checks.py
"""
import csv
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

import replay as R   # re-runs the replay (silently exits only on mismatch); reuses its tables

HERE = Path(__file__).resolve().parent
u, cell, pub, RANGE, SEG = R.u, R.cell, R.pub, R.RANGE, R.SEGMENTS
claimed = {k: v for k, v in cell.items() if k not in R.NOT_REPRODUCED}


def printed(col, g, rule):
    c = g * 100
    return {"trunc": math.trunc(c), "round": round(c), "floor": math.floor(c)}[rule]


print("\n=== 1. Printing rule over the %d claimed cells" % len(claimed))
for rule in ("trunc", "round", "floor"):
    n = sum(printed(c, g, rule) == round(pub[c][r - 1] * 100) for (c, r), (p, g) in claimed.items())
    print(f"   {rule:5s}: {n} of {len(claimed)} equal the printed value")
neg = {k: v for k, v in claimed.items() if v[1] < 0}
for rule in ("trunc", "round", "floor"):
    n = sum(printed(c, g, rule) == round(pub[c][r - 1] * 100) for (c, r), (p, g) in neg.items())
    print(f"   negative values only, {rule:5s}: {n} of {len(neg)}")

print("\n=== 2. Generating range per column vs Table 8 limits")
t8 = {"c3": "-17.5 to -13.5", "c4": "-17.5 to -13.5", "c2": "13.5 to 16.5 (sign missing)"}
t8.update({f"c{i}": "23.4 to 28.6" for i in range(5, 14)})
for c, (lo, hi) in RANGE.items():
    print(f"   {c:>3}: draws span {lo} to {hi}; Table 8 middle band: {t8[c]}")

print("\n=== 3. Draws used by two rows of the same column")
for c in RANGE:
    seen = {}
    for (cc, r), (p, g) in sorted(claimed.items()):
        if cc == c:
            seen.setdefault(p, []).append(r)
    dup = {p: rs for p, rs in seen.items() if len(rs) > 1}
    if dup:
        print(f"   {c:>3}: " + "; ".join(f"draw {p} -> rows x{rs[0]}, x{rs[1]} (published {pub[c][rs[0]-1]}, {pub[c][rs[1]-1]})"
                                         for p, rs in sorted(dup.items())))

print("\n=== 4. Unclaimed cells (rows x4-x20) that equal a draw within 3 positions of a claimed segment")
n_unclaimed = n_hit = 0
expected = 0.0
for c, (lo, hi) in RANGE.items():
    ps = [p for (cc, r), (p, g) in claimed.items() if cc == c]
    window = range(min(ps) - 3, max(ps) + 4)
    for r in range(4, 21):
        if (c, r) in claimed:
            continue
        n_unclaimed += 1
        expected += len(window) / (100 * (hi - lo))
        hits = [p for p in window if int(np.trunc((lo + (hi - lo) * u[p]) * 100)) == round(pub[c][r - 1] * 100)]
        if hits:
            n_hit += 1
            print(f"   {c:>3} x{r}: {pub[c][r-1]} equals draw(s) {hits}")
print(f"   {n_hit} of {n_unclaimed} unclaimed cells match some draw in their column's window; "
      f"about {expected:.1f} expected by chance. They are not claimed.")

print("\n=== 5. Table 9 recomputed from Table 7 with the Table 8 limits (0 below, 1 inside, 2 above)")
lim = {"c1": (13.5, 16.5), "c2": (13.5, 16.5), "c3": (-17.5, -13.5), "c4": (-17.5, -13.5)}
lim.update({f"c{i}": (23.4, 28.6) for i in range(5, 14)})
t7 = list(csv.reader(open(HERE / "table7_raw_voltages.csv")))
t9 = list(csv.reader(open(HERE / "table9_discretized.csv")))
mis = []
for r in range(1, 21):
    for j in range(1, 14):
        c = t7[0][j]
        v = float(t7[r][j])
        d = 0 if v < lim[c][0] else (1 if v <= lim[c][1] else 2)
        if d != int(t9[r][j]):
            mis.append((t7[r][0], c, v, d, int(t9[r][j])))
print(f"   {len(mis)} of 260 cells of Table 9 differ from the recomputation.")
by = {}
for x, c, v, d, p in mis:
    by.setdefault(c, []).append(x)
for c, xs in by.items():
    print(f"   {c}: {len(xs)} rows ({', '.join(xs)})")
print("   e.g. c3 is about -7.7 V in every row of Table 7, above -13.5, which Table 8 codes 2; Table 9 prints 0 in all 20 rows.")

print("\n=== 6. Approximation quality gamma of single attributes, from Table 9 (positive region / 20)")
D = [int(t9[r][14]) for r in range(1, 21)]


def gamma(cols):
    key = [tuple(t9[r][j] for j in cols) for r in range(1, 21)]
    pos = 0
    for k in set(key):
        idx = [i for i in range(20) if key[i] == k]
        if len({D[i] for i in idx}) == 1:
            pos += len(idx)
    return Fraction(pos, 20)


quoted = {1: "0", 4: "0", 5: "1/10", 6: "1/20", 8: "3/20"}
for j, q in quoted.items():
    print(f"   c{j}: recomputed {gamma([j])}, text quotes {q}")
print(f"   {{c5, c6, c8}} together: {gamma([5, 6, 8])}; all 13 attributes: {gamma(list(range(1, 14)))}")
same = lambda a, b: all(t9[r][a] == t9[r][b] for r in range(1, 21))
print("   equivalent attributes in Table 9: c6 == c7:", same(6, 7), "; c1 == c2 == c3 == c9:",
      same(1, 2) and same(2, 3) and same(3, 9), "; c4 == c10 == c11 == c12 == c13:",
      all(same(4, k) for k in (10, 11, 12, 13)))

print("\n=== 7. Other irregular cells")
print("   x19, c3 prints -73.7; every other c3 value lies between -7.8 and -7.5")
print("   x1-x3 repeat one value in c1, c2, c4 (-16.95, -16.95, -14.92) and c11 repeats 24.67 in x2, x3")
print("   x20, c12 (24.47) equals x17, c13 (24.47), a draw replayed at position 1297")

print("\n=== 8. Chance of each segment (cells equal their draws), per fixed start position")
tot = 0.0
for col, r0, r1, p0, step in SEG:
    lo, hi = RANGE[col]
    n = sum(1 for r in range(r0, r1 + 1) if (col, r) in claimed)
    lg = n * math.log10(100 * (hi - lo))
    tot += lg
    print(f"   {col:>3} x{r0}-x{r1} from draw {p0} ({'+' if step > 0 else '-'}1): {n} cells, about 10^-{lg:.1f}")
print(f"   Searching about 1,500 start positions per segment costs about 3.2 orders of magnitude; "
      f"the shortest segments (3 cells) are weak on their own, the whole set is not.")

print("\n=== 9. Columns with no claimed run: any 7-row window of x4-x20 that tracks 20,000 stream draws?")
from numpy.lib.stride_tricks import sliding_window_view as sw
s20 = np.random.RandomState(5489).random_sample(20000)
for c in ("c1", "c5", "c8", "c9"):
    v = np.array([float(r[t7[0].index(c)]) for r in t7[1:]])
    hits = 0
    for a in range(3, 14):
        w = v[a:a + 7]
        if np.ptp(w) == 0:
            continue
        for ww in (w, w[::-1]):
            W = sw(s20, 7)
            Wc = W - W.mean(1, keepdims=True)
            wc = ww - ww.mean()
            r = (Wc @ wc) / np.sqrt((Wc ** 2).sum(1) * (wc ** 2).sum())
            hits += int((r > 0.998).sum())
    print(f"   {c}: {hits} windows with correlation > 0.998 (a hit or two is expected by chance; the full-table screen in screen/ files none for {c})")
