"""Read the plotted dots of Figure 4A out of the article PDF and convert them to S/P units.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF saved as
sources/10.3390--vetsci13101095.pdf (open access, not redistributed with this repository).
Writes two CSV files that the other scripts read:

  axes.csv      the y-axis tick marks of Figure 4A: PDF y coordinate (pt) and tick label
  <name>.csv    one row per plotted dot: group, dot number (drawing order within the group),
                PDF x and y coordinates (pt) and the S/P value read off the y axis

How it works: on PDF page 12 every dot of the Figure 4A strip plot is a filled path of eight
Bezier segments with fill opacity 0.25 (blue-grey for the INgezim-negative group, rose for the
positive group), 1.06 pt wide. Its centre is the centre of its bounding box. The y axis is
calibrated from the six tick marks (short horizontal strokes left of the axis, labels 0.0-2.5):
S/P = a + b * y_pt, least squares. The dashed cutoff line is read as a check (it should be 0.30).
Dots are kept in the order in which the PDF draws them (the row order of the plotted data).

Run:  python extract_figure_points.py
"""
import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--vetsci13101095.pdf"
NAME = "Veterinary-Sciences-2026-PMC13709942-10.3390--vetsci13101095-dp238l-elisa-sp-dots"
PAGE = 12  # 1-based PDF page of Figure 4


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    page = fitz.open(str(PDF))[PAGE - 1]
    drawings = [d for d in page.get_drawings(extended=True) if "rect" in d]
    # dots: filled 8-segment paths with opacity 0.25; the fill colour tells the two groups apart
    dots = {"Negative": [], "Positive": []}
    for d in drawings:
        if d.get("type") == "f" and len(d["items"]) == 8 and d.get("fill_opacity") == 0.25:
            r = d["rect"]
            group = "Negative" if d["fill"][0] < 0.6 else "Positive"
            dots[group].append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    # y-axis tick marks: horizontal strokes 1.77 pt long just left of the axis (x = 183.6-185.4)
    ticks = sorted(d["rect"].y0 for d in drawings
                   if d["rect"].height == 0 and 183 < d["rect"].x0 < 184 and 1.5 < d["rect"].width < 2
                   and 255 < d["rect"].y0 < 370)
    labels = sorted((float(w[4]) for w in page.get_text("words")
                    if 170 < w[0] < 183 and 255 < w[1] < 370 and re.fullmatch(r"\d\.\d", w[4])), reverse=True)  # top tick = largest label
    if len(ticks) != 6 or len(labels) != 6:
        sys.exit(f"expected 6 ticks and 6 labels, found {len(ticks)} and {len(labels)}")
    b, a = np.polyfit(ticks, labels, 1)  # S/P = a + b * y_pt
    resid = np.abs(a + b * np.array(ticks) - np.array(labels)).max()
    cutoff_y = next(d["rect"].y0 for d in drawings
                    if d.get("dashes") and d["rect"].height == 0 and d["rect"].width > 100
                    and 185 < d["rect"].x0 < 186 and 255 < d["rect"].y0 < 365)
    print(f"axis: S/P = {a:.6f} + {b:.8f} * y_pt; largest tick residual {resid:.2e}; "
          f"dashed line at S/P = {a + b * cutoff_y:.4f}")
    with open(HERE / "axes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tick_y_pt", "tick_label"])
        for y, v in zip(ticks, labels):
            w.writerow([f"{y:.3f}", f"{v:g}"])
    rows = []
    for group in ("Negative", "Positive"):
        for i, (x, y) in enumerate(dots[group], 1):
            rows.append({"group": group, "dot": i, "x_pt": f"{x:.4f}", "y_pt": f"{y:.5f}",
                         "S/P value": f"{a + b * y:.7f}"})
    with open(HERE / f"{NAME}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {NAME}.csv: {len(dots['Negative'])} Negative and {len(dots['Positive'])} Positive dots")


if __name__ == "__main__":
    main()
