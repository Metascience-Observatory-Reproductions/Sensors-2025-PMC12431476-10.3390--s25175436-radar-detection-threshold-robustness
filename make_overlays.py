"""Overlay the generated values on Figure 10 (page 13) of the article PDF.

Left: the figure as published.  Right: the same figure with
  - every dot of panel (b) that replay.py reproduces circled in red,
  - the generated value (lo + (hi - lo) * u of NumPy RandomState(100).random_sample()) drawn as a
    black cross at the dot's own x position and the y position of the generated value,
  - the markers of panel (a), which are not reproduced, circled in grey,
  - each reproduced series labelled with its stream positions and constants.

Writes overlays/figure_10_overlay.png and overlays/figure_10_zoom_100000_samples.png.
Needs PyMuPDF, NumPy and matplotlib.  Run replay.py first: it writes compare.csv.
The PDF goes in sources/ (see extract_points.py).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s25175436.pdf"
OUT = HERE / "overlays"
PAGE = 12            # 0-based: page 13
ZOOM = 6             # render scale (pixels per pt)
TOL_PT = 0.01        # as in replay.py: a dot is reproduced within this many points
RED = "#d62728"
PAD_R = 70           # extra white space right of the page crop, in pt, for the series labels

# series name -> (label, colour of the series' text box)
RECIPES = {
    "1000 samples": ("draws 0-20\n1.540 + 0.035 u", "#0000ff"),
    "10,000 samples": ("draws 21-41\n1.549215 + 0.01557 u", "#ff0000"),
    "100,000 samples": ("draws 42-62\n1.5562215 + 0.001557 u", "#00a000"),
}


def render(page, clip):
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    # y axis of panel (b): value = value_at_pt0 + value_per_pt * y_pt
    with open(HERE / "figure_axes.csv", encoding="utf-8") as f:
        ax_row = next(csv.DictReader(f))
    v0, per_pt = float(ax_row["value_at_pt0"]), float(ax_row["value_per_pt"])

    gen = {}
    for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
        for name in RECIPES:
            gen[(name, int(r["Number of experiment"]))] = (float(r[f"{name}_generated"]), float(r[f"{name}_diff"]))

    b = []           # panel (b) dots: reproduced when within TOL_PT, as replay.py counts them
    for r in csv.DictReader(open(HERE / "figure_points.csv", encoding="utf-8")):
        g, diff = gen[(r["series"], int(r["Number of experiment"]))]
        y = float(r["y_pt"])
        b.append({"series": r["series"], "x": float(r["x_pt"]), "y": y, "y_gen": (g - v0) / per_pt,
                  "diff_pt": diff / per_pt, "ok": abs(diff / per_pt) <= TOL_PT})
    a = [{"x": float(r["x_pt"]), "y": float(r["y_pt"])}
         for r in csv.DictReader(open(HERE / "figure_points_10a.csv", encoding="utf-8"))]
    sim = [r for r in b if r["ok"]]
    other_b = [r for r in b if not r["ok"]]
    n_all = len(a) + len(b)

    doc = fitz.open(PDF)
    page = doc[PAGE]
    xs = [r["x"] for r in a + b]
    ys = [r["y"] for r in a + b]
    # crop: the whole figure (both panels, axes, tick labels, legends, (a)/(b) captions);
    # the right margin holds the series labels
    clip = fitz.Rect(max(min(xs) - 52, 0), min(ys) - 14, min(max(xs) + 80, page.rect.width), max(ys) + 44)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    xy = lambda rows, k="y": ([r["x"] for r in rows], [r[k] for r in rows])
    fig_w = 8.0 * (clip.width + PAD_R) / clip.width
    fig_h = 8.0 * clip.height / clip.width + 1.0
    fig_, axes = plt.subplots(1, 2, figsize=(2 * fig_w, fig_h), dpi=125)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1 + PAD_R)      # white strip on the right holds the series labels
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 10 as published", fontsize=11)
    axes[1].set_title(f"Figure 10: {len(sim)} of {n_all} dots reproduced by "
                      "NumPy RandomState(100).random_sample()", fontsize=11)
    ax = axes[1]
    ax.scatter(*xy(a), s=60, facecolors="none", edgecolors="0.45", linewidths=0.9)
    ax.scatter(*xy(other_b), s=60, facecolors="none", edgecolors="0.45", linewidths=0.9)
    ax.scatter(*xy(sim), s=70, facecolors="none", edgecolors="white", linewidths=2.4, zorder=3)
    ax.scatter(*xy(sim), s=70, facecolors="none", edgecolors=RED, linewidths=1.0, zorder=4)
    ax.scatter(*xy(sim, "y_gen"), s=22, marker="+", color="black", linewidths=0.8, zorder=5)
    # series labels in the right margin, level with where each series sits
    x_lab = max(xs) + 10
    for (name, (label, col)), ypos in zip(RECIPES.items(), (-1, 0, 1)):
        rows = [r for r in sim if r["series"] == name]
        if not rows:
            continue
        y_lab = {-1: 322.0, 0: 345.0, 1: 368.0}[ypos]
        ax.annotate(f"{name}\n{label}", (x_lab, y_lab), ha="left", va="center", fontsize=6, color="black",
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, lw=1.0))
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (lo + (hi - lo) u)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", label="extracted dot, not reproduced"),
    ]
    fig_.legend(handles=handles, loc="lower center", ncol=3, fontsize=9, frameon=False)
    fig_.text(0.5, 0.075, f"max |published - generated| in this figure: "
              f"{max(abs(r['diff_pt']) for r in sim):.4f} pt (one axis unit = {1 / abs(per_pt):.0f} pt); "
              "draws are 0-based positions of one stream", ha="center", fontsize=8, color="0.3")
    fig_.subplots_adjust(left=0.005, right=0.995, top=0.92, bottom=0.12, wspace=0.02)
    fig_.savefig(OUT / "figure_10_overlay.png")
    plt.close(fig_)

    # close-up of the densest series, to show the crosses sit on the dots
    name = "100,000 samples"
    col = [r for r in sim if r["series"] == name]
    cx, cy = xy(col)
    zc = fitz.Rect(min(cx) - 12, min(min(cy), min(r["y_gen"] for r in col)) - 18,
                   max(cx) + 12, max(max(cy), max(r["y_gen"] for r in col)) + 18)
    zimg = render(page, zc)
    fz, axz = plt.subplots(figsize=(8, 8 * zc.height / zc.width + 0.8), dpi=125)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    axz.scatter(cx, cy, s=260, facecolors="none", edgecolors="white", linewidths=3.0, zorder=3)
    axz.scatter(cx, cy, s=260, facecolors="none", edgecolors=RED, linewidths=1.2, zorder=4)
    axz.scatter(*xy(col, "y_gen"), s=120, marker="+", color="black", linewidths=1.2, zorder=5)
    axz.set_xlim(zc.x0, zc.x1)
    axz.set_ylim(zc.y1, zc.y0)
    axz.axis("off")
    axz.set_title(f"Figure 10b, {name} (close-up): {len(col)} of {len(col)} dots reproduced\n"
                  "red ring = published dot, black + = 1.5562215 + 0.001557 u (draws 42-62)", fontsize=10)
    fz.tight_layout()
    fz.savefig(OUT / "figure_10_zoom_100000_samples.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
