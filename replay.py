"""Regenerate the 63 plotted dots of Fig. 10b (page 13) from NumPy's legacy Mersenne Twister, seed 100.

Paper: "Radar Target Detection Based on Linear Fusion of Two Features", Sensors 25(17), 5436 (2025),
https://doi.org/10.3390/s25175436

figure_points.csv holds the dots read off the article PDF (see extract_points.py): each y position,
converted to axis units with the plot's grid lines, is one value ("published" below).  The recipe:

    rs = np.random.RandomState(100)
    u = rs.random_sample(63)                       # one stream, drawn in order
    "1000 samples"    = 1.540     + 0.035      * u[0:21]
    "10,000 samples"  = 1.549215  + 0.01557    * u[21:42]
    "100,000 samples" = 1.5562215 + 0.001557   * u[42:63]

A dot is reproduced when its y position, as drawn, lies within TOL_PT points of the generated one
(the PDF stores the positions with about 0.001 pt resolution).  Writes compare.csv (published,
generated, diff for each series and experiment), prints a summary whose last line reads
"N of N claimed dots reproduced ...", and exits non-zero on any mismatch.

Run:  python replay.py        (needs only numpy)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL_PT = 0.01          # allowed difference in y position, in PDF points (1/72 inch)
SEED = 100
SERIES = [             # (name, lo, hi, first draw): value = lo + (hi - lo) * u
    ("1000 samples", 1.540, 1.575, 0),
    ("10,000 samples", 1.549215, 1.564785, 21),
    ("100,000 samples", 1.5562215, 1.5577785, 42),
]


def main():
    u = np.random.RandomState(SEED).random_sample(63)
    with open(HERE / "figure_axes.csv", encoding="utf-8") as f:
        value_per_pt = abs(float(next(csv.DictReader(f))["value_per_pt"]))   # first row: the y axis
    tol = TOL_PT * value_per_pt
    with open(HERE / "figure_points.csv", encoding="utf-8") as f:
        pts = list(csv.DictReader(f))
    out = {k: {} for k in range(1, 22)}
    ok = n = 0
    worst = 0.0
    for name, lo, hi, start in SERIES:
        k_ok = 0
        for r in (p for p in pts if p["series"] == name):
            k = int(r["Number of experiment"])
            pub = float(r["value"])
            gen = float(lo + (hi - lo) * u[start + k - 1])
            d = pub - gen
            out[k][name] = (r["value"], repr(gen), "0" if d == 0 else f"{d:.2e}")
            worst = max(worst, abs(d) / value_per_pt)
            n += 1
            if abs(d) <= tol:
                ok += 1
                k_ok += 1
        print(f"{name}: {k_ok} of 21 dots reproduced (draws {start} to {start + 20}, {lo} to {hi})")
    cols = [s[0] for s in SERIES]
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Number of experiment"] + [f"{c}_{x}" for c in cols for x in ("published", "generated", "diff")])
        for k in range(1, 22):
            w.writerow([k] + [v for c in cols for v in out[k][c]])
    print(f"largest difference {worst:.4f} pt")
    print(f"{ok} of {n} claimed dots reproduced within {TOL_PT} pt (NumPy RandomState seed {SEED}, 3 series)")
    sys.exit(0 if ok == n and n == 63 else 1)


if __name__ == "__main__":
    main()
