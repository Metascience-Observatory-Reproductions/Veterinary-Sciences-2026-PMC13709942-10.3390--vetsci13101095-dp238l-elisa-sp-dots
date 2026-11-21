"""Regenerate the S/P values plotted in Figure 4A from NumPy's np.random.seed(123); np.random.randn().

Paper: "Development and Preliminary Validation of a Recombinant DP238L-Based Indirect ELISA for the
Serological Detection of African Swine Fever Virus Antibodies", Veterinary Sciences 13(10), 1095, 2026.
https://doi.org/10.3390/vetsci13101095

The values are the heights of the 518 dots of Figure 4A (individual S/P values of the INgezim-negative
and INgezim-positive sera), read from the vector graphics of the article PDF by
extract_figure_points.py and written to the CSV next to this script. The recipe, in NumPy only:

    np.random.seed(123)
    z = np.random.randn(726)                          # standard normals, in stream order
    negative = max(0.11 + 0.05 * z[0:376],   0.01)    # one value per dot, in drawing order
    positive = max(1.25 + 0.45 * z[584:726], 0.35)    # draws 376-583 are not used by any dot

Eleven dots are not claimed: their heights are not the recipe's (OVERWRITTEN below; seven negative,
four positive). replay.py checks that the other 507 dots equal the recipe and that these 11 do not.

A dot position in a PDF has no printed digits: the y coordinates are stored as 32-bit floats
(0.00003 pt) and the tick marks fix the scale to better than 1e-6 S/P, so the comparison uses a
tolerance of TOL = 1e-5 S/P (0.0004 pt, under 0.04% of the 1.06 pt dot diameter) instead of a
printed rounding step.

Run:  python replay.py      (needs only numpy; writes compare.csv and not_reproduced.csv; exits
                             non-zero on any mismatch)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "Veterinary-Sciences-2026-PMC13709942-10.3390--vetsci13101095-dp238l-elisa-sp-dots.csv"
TOL = 1e-5  # S/P units; see the docstring

# group -> (first stream position, number of dots, mean, sd, lower bound of the plotted value)
RECIPE = {"Negative": (0, 376, 0.11, 0.05, 0.01), "Positive": (584, 142, 1.25, 0.45, 0.35)}
# dots (1-based, drawing order within the group) whose height is not the recipe's value
OVERWRITTEN = {"Negative": {97, 105, 146, 197, 225, 308, 349}, "Positive": {9, 16, 19, 132}}


def main():
    np.random.seed(123)
    z = np.random.randn(726)
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    claimed, other, bad = [], [], []
    for r in rows:
        start, n, mean, sd, bound = RECIPE[r["group"]]
        dot = int(r["dot"])
        raw = mean + sd * z[start + dot - 1]
        published = float(r["S/P value"])
        gen = max(raw, bound)
        diff = published - gen
        out = {"group": r["group"], "dot": dot, "stream_position": start + dot - 1, "x_pt": r["x_pt"],
               "y_pt": r["y_pt"], "published": r["S/P value"], "generated": repr(float(gen)),
               "diff": "0" if diff == 0 else f"{diff:.2e}", "unclipped": repr(float(raw))}
        if dot in OVERWRITTEN[r["group"]]:
            other.append(out)
            if abs(diff) <= TOL:
                bad.append(f"{r['group']} dot {dot} is listed as overwritten but equals the recipe")
        else:
            claimed.append((out, raw < bound))
            if abs(diff) > TOL:
                bad.append(f"{r['group']} dot {dot}: published {published:.6f}, generated {gen:.6f}")
    for name, rows_out in (("compare.csv", [c[0] for c in claimed]), ("not_reproduced.csv", other)):
        with open(HERE / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
            w.writeheader()
            w.writerows(rows_out)
    for g in RECIPE:
        c = [(o, b) for o, b in claimed if o["group"] == g]
        print(f"{g}: {len(c)} dots claimed, {sum(b for _, b in c)} of them held at the bound {RECIPE[g][4]}, "
              f"{len(OVERWRITTEN[g])} not claimed; largest |diff| "
              f"{max(abs(float(o['published']) - float(o['generated'])) for o, _ in c):.2e}")
    for m in bad:
        print("MISMATCH:", m)
    n_ok = len(claimed) - sum("dot" in m and "published" in m for m in bad)
    n_held = sum(b for _, b in claimed)
    print(f"{n_ok} of {len(claimed)} plotted S/P values within {TOL:g} of np.random.seed(123); randn() "
          f"({n_ok - n_held} as drawn, {n_held} at the bound); 11 dots not claimed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
