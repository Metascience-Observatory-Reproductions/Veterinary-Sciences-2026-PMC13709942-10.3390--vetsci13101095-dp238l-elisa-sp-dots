"""Overlay the generated S/P values on Figure 4A of the article PDF.

Left: the figure as published. Right: the same figure with
  - a red ring around every dot that replay.py reproduces,
  - a black + at the generated value (mean + sd * z of np.random.seed(123); randn, held at the
    group's lower bound), at the dot's own x position and the y position of the generated value,
  - a grey ring around every dot that is not claimed (not_reproduced.csv),
  - each group labelled with its stream positions and constants.

Writes overlays/figure_4_overlay.png and overlays/figure_4_zoom_negative.png. Needs PyMuPDF, NumPy and
matplotlib. Run replay.py first: it writes compare.csv and not_reproduced.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--vetsci13101095.pdf"
NAME = "Veterinary-Sciences-2026-PMC13709942-10.3390--vetsci13101095-dp238l-elisa-sp-dots"
OUT = HERE / "overlays"
ZOOM = 6  # render scale, pixels per pt
PAGE = 12
LABEL = {"Negative": "draws 0-375\n0.11 + 0.05 z, min 0.01", "Positive": "draws 584-725\n1.25 + 0.45 z, min 0.35"}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    ax_rows = list(csv.DictReader(open(HERE / "axes.csv")))
    b, a = np.polyfit([float(r["tick_label"]) for r in ax_rows], [float(r["tick_y_pt"]) for r in ax_rows], 1)
    y_of = lambda v: a + b * v          # y position (pt) of an S/P value
    dots = {(r["group"], int(r["dot"])): r for r in csv.DictReader(open(HERE / f"{NAME}.csv", encoding="utf-8"))}
    rep = {(r["group"], int(r["dot"])): r for r in csv.DictReader(open(HERE / "compare.csv"))}
    off = {(r["group"], int(r["dot"])): r for r in csv.DictReader(open(HERE / "not_reproduced.csv"))}
    page = fitz.open(PDF)[PAGE - 1]
    xs = np.array([float(r["x_pt"]) for r in dots.values()])
    ys = np.array([float(r["y_pt"]) for r in dots.values()])
    # crop: the dots with a margin for the axis, its label, the category labels and the panel letter
    clip = fitz.Rect(xs.min() - 50, ys.min() - 18, xs.max() + 22, ys.max() + 36)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    def pts(keys, table, ycol):
        x = [float(dots[k]["x_pt"]) for k in keys]
        y = [ycol(k) for k in keys]
        return x, y

    k_rep, k_off = list(rep), list(off)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), dpi=200)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 4A as published", fontsize=11)
    axes[1].set_title(f"Figure 4A: {len(k_rep)} of {len(dots)} dots reproduced by NumPy np.random.seed(123); randn()",
                      fontsize=9.5)
    ax = axes[1]
    ax.scatter(*pts(k_off, off, lambda k: float(dots[k]["y_pt"])), s=34, facecolors="none", edgecolors="0.45", linewidths=0.9)
    ax.scatter(*pts(k_rep, rep, lambda k: float(dots[k]["y_pt"])), s=22, facecolors="none", edgecolors="#d62728", linewidths=0.5)
    ax.scatter(*pts(k_rep, rep, lambda k: y_of(float(rep[k]["generated"]))), s=9, marker="+", color="black", linewidths=0.5)
    for g, xy in (("Negative", (221, 330)), ("Positive", (clip.x1 - 60, 271))):
        ax.annotate(LABEL[g], xy, ha="center", va="center", fontsize=6, color="#d62728",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.5, alpha=0.92))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="published dot, not reproduced"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    maxd = max(abs(float(r["diff"])) for r in rep.values())
    fig.text(0.5, 0.055, f"largest |published - generated| in this figure: {maxd:.1e} S/P", ha="center",
             fontsize=7.5, color="0.3")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1, wspace=0.03)
    fig.savefig(OUT / "figure_4_overlay.png")
    plt.close(fig)

    # close-up of the negative strip (dense), to show the crosses sit on the dots
    kn = [k for k in dots if k[0] == "Negative"]
    cx = np.array([float(dots[k]["x_pt"]) for k in kn])
    cy = np.array([float(dots[k]["y_pt"]) for k in kn])
    zc = fitz.Rect(cx.min() - 4, cy.min() - 4, cx.max() + 4, cy.max() + 4)
    zimg = np.frombuffer(
        (p := page.get_pixmap(matrix=fitz.Matrix(24, 24), clip=zc)).samples, np.uint8).reshape(p.h, p.w, p.n)[..., :3]
    fz, axz = plt.subplots(figsize=(9, 9 * zc.height / zc.width + 0.7), dpi=150)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    kr = [k for k in kn if k in rep]
    ko = [k for k in kn if k in off]
    axz.scatter(*pts(ko, off, lambda k: float(dots[k]["y_pt"])), s=60, facecolors="none", edgecolors="0.45", linewidths=0.9)
    axz.scatter(*pts(kr, rep, lambda k: float(dots[k]["y_pt"])), s=45, facecolors="none", edgecolors="#d62728", linewidths=0.6)
    axz.scatter(*pts(kr, rep, lambda k: y_of(float(rep[k]["generated"]))), s=24, marker="+", color="black", linewidths=0.7)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title(f"Figure 4A, Negative group (close-up): {len(kr)} of {len(kn)} dots reproduced\n"
                  "red ring = published dot, black + = generated value, grey ring = not reproduced", fontsize=8)
    fz.tight_layout()
    fz.savefig(OUT / "figure_4_zoom_negative.png")
    plt.close(fz)
    print("wrote", sorted(q.name for q in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
