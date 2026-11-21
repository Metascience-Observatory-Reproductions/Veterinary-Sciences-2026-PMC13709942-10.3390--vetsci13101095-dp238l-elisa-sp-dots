"""Consistency checks for the Figure 4A dots that need no generator for the paper's own statistics.

Run:  python checks.py        (needs numpy and scipy; run replay.py first)
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
NAME = "Veterinary-Sciences-2026-PMC13709942-10.3390--vetsci13101095-dp238l-elisa-sp-dots"
TOL = 1e-5
RECIPE = {"Negative": (0, 376, 0.11, 0.05, 0.01), "Positive": (584, 142, 1.25, 0.45, 0.35)}

rows = list(csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8")))
neg = np.array([float(r["S/P value"]) for r in rows if r["group"] == "Negative"])
pos = np.array([float(r["S/P value"]) for r in rows if r["group"] == "Positive"])
xneg = np.array([float(r["x_pt"]) for r in rows if r["group"] == "Negative"])
xpos = np.array([float(r["x_pt"]) for r in rows if r["group"] == "Positive"])
print(f"1. Dots read from Figure 4A: {len(neg)} Negative, {len(pos)} Positive ({len(neg) + len(pos)} in all).")
ax = list(csv.DictReader(open(HERE / "axes.csv")))
ty = np.array([float(a["tick_y_pt"]) for a in ax])
tv = np.array([float(a["tick_label"]) for a in ax])
b, a = np.polyfit(ty, tv, 1)
print(f"   Axis calibration S/P = {a:.6f} + ({b:.8f}) * y_pt; largest tick residual {np.abs(a + b * ty - tv).max():.1e}. "
      f"Paper: 376 comparator-negative and 142 comparator-positive sera.")

# 2. the paper's statistics from the dots --------------------------------------------------------
print("2. Statistics the paper prints for the 376 negative sera, recomputed from the Figure 4A dots "
      "(paper value in brackets):")
q = np.percentile(neg, [25, 50, 75, 95, 97.5, 99])
print(f"   median {q[1]:.3f} [0.108]; IQR {q[2] - q[0]:.3f} [0.069]; 95/97.5/99th percentiles "
      f"{q[3]:.3f}/{q[4]:.3f}/{q[5]:.3f} [0.198/0.220/0.337]")
print(f"   skewness {stats.skew(neg):.2f} [1.51]; excess kurtosis {stats.kurtosis(neg):.2f} [6.04]; "
      f"mean + 3 SD (sample SD) {neg.mean() + 3 * neg.std(ddof=1):.3f} [0.290]")
auc = stats.mannwhitneyu(pos, neg).statistic / (len(pos) * len(neg))
print(f"3. ROC: AUC {auc:.4f} [0.9989]. ", end="")
cands = np.sort(np.r_[neg, pos])
youden = [((pos >= c).mean() + (neg < c).mean() - 1, c) for c in cands]
yj, yc = max(youden)
print(f"Maximum-Youden threshold {yc:.3f} [0.225]: sensitivity {100 * (pos >= yc).mean():.1f}% [99.3%], "
      f"specificity {100 * (neg < yc).mean():.1f}% [97.9%].")
tp, fn, tn, fp = int((pos >= 0.3).sum()), int((pos < 0.3).sum()), int((neg < 0.3).sum()), int((neg >= 0.3).sum())
po = (tp + tn) / 518
pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / 518 ** 2
print(f"4. At the cutoff 0.30 the dots give PPA {tp}/{tp + fn} [138/142], NPA {tn}/{tn + fp} [371/376], "
      f"overall {tp + tn}/518 [509/518], kappa {(po - pe) / (1 - pe):.3f} [0.956]; "
      f"{fp} negative dots at or above 0.30 and {fn} positive dots below it [5 and 4].")

# 3. what the recipe alone would give ------------------------------------------------------------
np.random.seed(123)
z = np.random.randn(726)
gen = {g: np.maximum(m + s * z[st:st + n], lo) for g, (st, n, m, s, lo) in RECIPE.items()}
disc_n, disc_p = int((gen["Negative"] >= 0.3).sum()), int((gen["Positive"] < 0.3).sum())
print(f"5. Recipe values alone: {disc_n} of 376 negative values at or above 0.30 and {disc_p} of 142 positive "
      f"values below it (unclipped draws: {int(((0.11 + 0.05 * z[:376]) >= 0.3).sum())} and "
      f"{int(((1.25 + 0.45 * z[584:726]) < 0.3).sum())}). The 5 + 4 discordant dots of item 4 are exactly the "
      f"{5 + 4} off-recipe dots in not_reproduced.csv that cross the cutoff.")
off = list(csv.DictReader(open(HERE / "not_reproduced.csv")))
cross = [o for o in off if (o["group"] == "Negative" and float(o["published"]) >= 0.3)
         or (o["group"] == "Positive" and float(o["published"]) < 0.3)]
rest = [o for o in off if o not in cross]
print(f"   not_reproduced.csv: {len(off)} dots, of which {len(cross)} cross the cutoff; the other {len(rest)} are "
      f"{[(o['group'], o['dot'], o['published'][:6]) for o in rest]}.")

# 4. controls ------------------------------------------------------------------------------------
print("6. Controls (every other start position of the same stream, same mean, SD and bound as the recipe):")
big = np.random.RandomState(123).standard_normal(6000)
for g, (st, n, m, s, lo) in RECIPE.items():
    p = neg if g == "Negative" else pos
    best = []
    for start in range(0, 6000 - n):
        if start == st:
            continue
        w = np.maximum(m + s * big[start:start + n], lo)
        best.append(int((np.abs(w - p) <= TOL).sum()))
    own = int((np.abs(gen[g] - p) <= TOL).sum())
    print(f"   {g}: {own} of {n} dots within {TOL:g} at the recipe's start {st}; the most at any other of the "
          f"{len(best)} start positions tried (0-{6000 - n - 1}) is {max(best)}.")
# rounding of the draws
for dec in (5, 4, 3, 2):
    k = sum(int((np.abs(np.maximum(np.round(m + s * z[st:st + n], dec), lo) - (neg if g == 'Negative' else pos)) <= TOL).sum())
            for g, (st, n, m, s, lo) in RECIPE.items())
    print(f"   rounding the drawn values to {dec} decimals leaves {k} of 518 dots within {TOL:g}.")
# unconstrained fit of the as-drawn dots
for g, (st, n, m, s, lo) in RECIPE.items():
    p = neg if g == "Negative" else pos
    raw = m + s * z[st:st + n]
    ok = (np.abs(gen[g] - p) <= TOL) & (raw >= lo)
    bb, aa = np.polyfit(z[st:st + n][ok], p[ok], 1)
    print(f"   free fit of the {int(ok.sum())} {g} dots drawn above the bound: {aa:.5f} + {bb:.5f} z (recipe {m} + {s} z).")

# 5. horizontal positions --------------------------------------------------------------------------
print("7. Horizontal positions (jitter) of the dots, not part of the recipe:")
for g, x in (("Negative", xneg), ("Positive", xpos)):
    h = np.histogram(x, bins=8)[0]
    print(f"   {g}: x range {x.min():.2f}-{x.max():.2f} pt (width {x.max() - x.min():.2f}), counts in 8 equal bins {h.tolist()}.")
sl = np.lib.stride_tricks.sliding_window_view
u = np.random.RandomState(123).random_sample(12000)
for g, x in (("Negative", xneg), ("Positive", xpos)):
    xs = (x - x.mean()) / x.std()
    out = []
    for nm, s in (("normal", big), ("uniform", u)):
        w = sl(s, len(x))
        w = (w - w.mean(1, keepdims=True)) / w.std(1, keepdims=True)
        out.append(f"{nm} {np.abs(w @ xs / len(x)).max():.2f}")
    print(f"   {g}: best |correlation| of x with {len(x)} consecutive seed-123 draws at any start: {', '.join(out)} "
          f"(chance level for {len(x)} values about 0.2).")
