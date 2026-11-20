"""Read the plotted markers and the value axes of Fig. 10 (page 13) from the article PDF.

Optional step: the output (figure_points.csv, figure_axes.csv, <name>.csv) is committed, so
replay.py and checks.py do not need the PDF or PyMuPDF.  To redo it:

    pip install pymupdf
    python extract_points.py            # reads sources/10.3390--s25175436.pdf

Fig. 10b: each dot is a filled circle (8 path items) of pure blue, red or green; the legend holds one
more of each (excluded: it is not at an integer experiment number).  The y position of
the circle's centre is converted to axis units with the plot's horizontal grid lines (1.535 to
1.58 in steps of 0.005, read from the printed tick labels) and the experiment number with the
vertical grid lines (0 to 22 in steps of 2).
Fig. 10a: blue circles (fill 0, 0.45, 0.74) and orange squares (stroke 0.85, 0.32, 0.1), with the
grid lines of its y axis (0 to 0.002 in steps of 0.0005).
"""
import csv
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s25175436.pdf"
NAME = "Sensors-2025-PMC12431476-10.3390--s25175436-radar-detection-threshold-robustness"
SERIES_B = {"1000 samples": (0.0, 0.0, 1.0), "10,000 samples": (1.0, 0.0, 0.0), "100,000 samples": (0.0, 1.0, 0.0)}


def rnd(c):
    return tuple(round(v, 2) for v in c)


def lines(page, xmin, xmax):
    """Grid lines (thin dark strokes) with their end points, x between xmin and xmax."""
    out = []
    for d in page.get_drawings():
        r = d["rect"]
        if d["type"] == "s" and len(d["items"]) == 1 and d["items"][0][0] == "l" and d.get("color") \
                and rnd(d["color"]) == (0.15, 0.15, 0.15) and r.x0 >= xmin and r.x1 <= xmax:
            out.append(d)
    return out


def main():
    page = fitz.open(PDF)[12]
    drawings = page.get_drawings()
    # ---- Fig. 10b axes: 10 horizontal grid lines = 1.535 ... 1.58; 12 vertical = 0 ... 22
    gl = lines(page, 320, 530)
    ygrid = sorted({round(d["rect"].y0, 3) for d in gl if d["rect"].height < 0.01 and d["rect"].width > 100}, reverse=True)
    xgrid = sorted({round(d["rect"].x0, 3) for d in gl if d["rect"].width < 0.01 and d["rect"].height > 100})
    assert len(ygrid) == 10 and len(xgrid) == 12, (ygrid, xgrid)
    yval = np.round(1.535 + 0.005 * np.arange(10), 3)
    xval = 2.0 * np.arange(12)
    ky = np.polyfit(ygrid, yval, 1)
    kx = np.polyfit(xgrid, xval, 1)
    resid = np.abs(np.polyval(ky, ygrid) - yval).max() / abs(ky[0])
    with open(HERE / "figure_axes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["panel", "axis", "tick_values", "tick_pt", "value_at_pt0", "value_per_pt", "max_tick_residual_pt"])
        w.writerow(["Fig10b", "y (Value)", " ".join(map(str, yval)), " ".join(f"{v:.3f}" for v in ygrid),
                    f"{ky[1]:.9f}", f"{ky[0]:.9e}", f"{resid:.2e}"])
        w.writerow(["Fig10b", "x (Number of experiment)", " ".join(map(str, xval)), " ".join(f"{v:.3f}" for v in xgrid),
                    f"{kx[1]:.6f}", f"{kx[0]:.9e}", ""])
    rows = []
    for name, col in SERIES_B.items():
        pts = []
        for d in drawings:
            if d.get("fill") and rnd(d["fill"]) == col and len(d["items"]) == 8:
                r = d["rect"]
                pts.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        pts.sort()
        # the legend marker (x = 340.28 pt) is the one circle not on an integer experiment number
        pts = [p for p in pts if abs(np.polyval(kx, p[0]) - round(np.polyval(kx, p[0]))) < 0.05]
        assert len(pts) == 21, (name, len(pts))
        for x_pt, y_pt in pts:
            rows.append((name, round(float(np.polyval(kx, x_pt))), x_pt, y_pt, float(np.polyval(ky, y_pt))))
    with open(HERE / "figure_points.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series", "Number of experiment", "x_pt", "y_pt", "value"])
        for s, k, x, y, v in rows:
            w.writerow([s, k, f"{x:.4f}", f"{y:.4f}", f"{v:.9f}"])
    with open(HERE / f"{NAME}.csv", "w", newline="") as f:
        w = csv.writer(f)
        names = list(SERIES_B)
        w.writerow(["Number of experiment"] + names)
        for k in range(1, 22):
            w.writerow([k] + [f"{[v for s, kk, x, y, v in rows if s == n and kk == k][0]:.7f}" for n in names])
    # ---- Fig. 10a
    g10a = lines(page, 90, 300)
    yg = sorted({round(d["rect"].y0, 3) for d in g10a if d["rect"].height < 0.01}, reverse=True)
    assert len(yg) == 5, yg
    k10 = np.polyfit(yg, [0, 0.0005, 0.001, 0.0015, 0.002], 1)
    blue, orange = [], []
    for d in drawings:
        r = d["rect"]
        if r.x1 > 300 or r.x0 < 90:
            continue
        if d.get("fill") and rnd(d["fill"]) == (0.0, 0.45, 0.74) and len(d["items"]) == 8:
            blue.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        if d["type"] == "s" and d.get("color") and rnd(d["color"]) == (0.85, 0.32, 0.1) and r.width < 3 and \
                (len(d["items"]) == 1 and d["items"][0][0] == "re" or len(d["items"]) == 4):
            orange.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    keep = lambda L: sorted(p for p in L if not (210 < p[0] < 225 and p[1] < 310))   # drop the legend marker
    with open(HERE / "figure_points_10a.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["series", "x_pt", "y_pt", "value"])
        for nm, L in (("Fused feature detection", keep(blue)), ("Convexhull detection", keep(orange))):
            assert len(L) == 23, (nm, len(L))
            for x, y in L:
                w.writerow([nm, f"{x:.4f}", f"{y:.4f}", f"{np.polyval(k10, y):.9f}"])
    print("wrote figure_axes.csv, figure_points.csv, figure_points_10a.csv and the wide table")


if __name__ == "__main__":
    main()
