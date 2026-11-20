"""Supporting observations for the Fig. 10 reproduction.  Needs numpy only; prints numbered results.

    python checks.py
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def rows(name):
    with open(HERE / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


axes = rows("figure_axes.csv")[0]
VPP = abs(float(axes["value_per_pt"]))             # axis units per PDF point (y of Fig. 10b)
pts = rows("figure_points.csv")
SERIES = ["1000 samples", "10,000 samples", "100,000 samples"]
vals = {s: np.array([float(r["value"]) for r in pts if r["series"] == s]) for s in SERIES}
u = np.random.RandomState(100).random_sample(63)


def fit(v, uu):
    """Least-squares v = lo + (hi - lo) * uu; returns lo, hi and the largest residual in pt."""
    A = np.c_[np.ones(len(uu)), uu]
    c = np.linalg.lstsq(A, v, rcond=None)[0]
    return c[0], c[0] + c[1], np.abs(v - A @ c).max() / VPP


print("1. Free fit of each series to its 21 consecutive draws (seed 100)")
for i, s in enumerate(SERIES):
    lo, hi, res = fit(vals[s], u[21 * i:21 * i + 21])
    print(f"   {s:16s} draws {21 * i:2d}-{21 * i + 20}: lo = {lo:.6f}, hi = {hi:.6f}, largest residual {res:.4f} pt")

print("2. Round bounds")
lo, hi, _ = fit(vals[SERIES[0]], u[0:21])
print(f"   1000 samples: bounds 1.540 and 1.575 (fit {lo:.6f}, {hi:.6f}; difference {abs(lo - 1.540) / VPP:.4f} and {abs(hi - 1.575) / VPP:.4f} pt)")
for i, s in ((1, SERIES[1]), (2, SERIES[2])):
    lo, hi, _ = fit(vals[s], u[21 * i:21 * i + 21])
    c, w = (lo + hi) / 2, hi - lo
    print(f"   {s}: centre {c:.6f}, width {w:.6f} = {w / 1.557:.5f} x 1.557; 1.557 x (1 -/+ {w / 2 / 1.557:.5f})")
print(f"   width ratios: 1000 / 10,000 = {0.035 / 0.01557:.3f}, 10,000 / 100,000 = {0.01557 / 0.001557:.3f}")
print("   with bounds rounded to 4 decimals the 10,000 series misses by "
      f"{abs(1.5492 - 1.549215) / VPP:.3f} pt at its lower bound alone, against a 0.002 pt fit residual")

print("3. Every other start in the first 3,000 draws of the stream (free lo/hi, largest residual in pt)")
big = np.random.RandomState(100).random_sample(3000)
for i, s in enumerate(SERIES):
    best = min((fit(vals[s], big[o:o + 21])[2], o) for o in range(0, 3000 - 21) if o != 21 * i)
    print(f"   {s:16s} true start {21 * i:2d}: best other start {best[1]:4d} leaves {best[0]:.1f} pt")

print("4. Other seeds (0 to 9,999), same 21 draws from the start of each seed's stream, free lo/hi")
res = np.array([fit(vals[SERIES[0]], np.random.RandomState(sd).random_sample(21))[2] for sd in range(10000)])
print(f"   1000 samples: seeds within 0.05 pt: {[int(x) for x in np.where(res < 0.05)[0]]}; "
      f"next best seed leaves {np.sort(res)[1]:.1f} pt")

print("5. Spread of the three series against the sample size")
sd = [vals[s].std(ddof=1) for s in SERIES]
for s, x, v in zip(SERIES, sd, (vals[s] for s in SERIES)):
    print(f"   {s:16s} mean {v.mean():.5f} sd {x:.5f} min {v.min():.5f} max {v.max():.5f} range/mean {100 * (v.max() - v.min()) / v.mean():.2f}%")
print(f"   sd ratios: 1000 / 10,000 = {sd[0] / sd[1]:.2f}, 10,000 / 100,000 = {sd[1] / sd[2]:.2f}; "
      f"for an estimate whose spread falls as 1/sqrt(n) each ratio would be near {np.sqrt(10):.2f}")
print(f"   paper: 'in the case of a sample size of 1000, the variation range of the detection threshold does not exceed 5%': "
      f"range/mean of the plotted 1000-sample series is {100 * (vals[SERIES[0]].max() - vals[SERIES[0]].min()) / vals[SERIES[0]].mean():.2f}%")

print("6. Fig. 10a (23 false alarm probabilities per method; y read with the 0 to 0.002 grid lines)")
a = rows("figure_points_10a.csv")
for name, printed in (("Fused feature detection", 3.27e-4), ("Convexhull detection", 7e-4)):
    v = np.array([float(r["value"]) for r in a if r["series"] == name])
    off = np.abs(v * 1e5 - np.round(v * 1e5))   # distance to the nearest multiple of 1e-5 (a count out of 100,000)
    neg = [int(i) + 1 for i in np.where(v < 0)[0]]
    print(f"   {name}: n {len(v)}, mean {v.mean():.6f}, sd {v.std(ddof=1):.3e} (paper: {printed:.2e}), min {v.min():.6f}; "
          f"values below 0 at experiments {neg}; distance to the nearest multiple of 1e-5: {off.min():.2f} to {off.max():.2f} units of 1e-5")
print("   Neither series matches the seed-100 stream (screen/out_10a: no hit in any generator of the index).")
print("   Largest |correlation| of the 23 values with any 23 consecutive seed-100 uniform draws in the first "
      "20,000 draws:")
big = np.random.RandomState(100).random_sample(20000)
for name in ("Fused feature detection", "Convexhull detection"):
    v = np.array([float(r["value"]) for r in a if r["series"] == name])
    z = (v - v.mean()) / v.std()
    best = max(abs(np.corrcoef(big[o:o + 23], z)[0, 1]) for o in range(20000 - 23))
    print(f"     {name}: {best:.2f}")
