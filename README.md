# Reproducing data in "Radar Target Detection Based on Linear Fusion of Two Features" with a random number generator

**Summary**

- The **63 plotted dots of Fig. 10b** ("variation in detection threshold for fused feature detection under different sample sizes", three series of 21 experiments) equal one stream of NumPy's legacy `RandomState(100).random_sample()`, scaled as `lo + (hi - lo) * u`: 63 of 63 dots reproduced within 0.01 pt. The series for 1000, 10,000 and 100,000 samples use draws 1-21, 22-42 and 43-63 (1-based), in that order.
- The bounds are round: 1.540 to 1.575 for 1000 samples, and 1.557 × (1 ∓ 0.5%) and 1.557 × (1 ∓ 0.05%) for 10,000 and 100,000 samples. No other stream start in the first 3,000 draws fits, and of seeds 0 to 9,999 only seed 100 fits the first series.
- The paper presents these as thresholds "calculated using the method proposed in this paper" from randomly sampled subsets of measured sea-clutter data. It does not say any value was drawn from a random number generator.
- The plotted spreads do not scale with sample size as a 1/√n estimate would (standard deviation ratios 2.08 and 12.52, against about 3.16 each).

## Paper

Yong Huang, Yunhao Luan, Yunlong Dong, Hao Ding, "Radar Target Detection Based on Linear Fusion of Two Features", *Sensors* 25(17), 5436 (2025). DOI: [10.3390/s25175436](https://doi.org/10.3390/s25175436); Europe PMC: [PMC12431476](https://europepmc.org/article/PMC/PMC12431476).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The paper has no data table or supplement for these values. They are the markers of Fig. 10b (page 13), drawn as vector circles in the PDF. `extract_points.py` reads each marker's centre and converts it to axis units with the plot's grid lines (y: 1.535 to 1.58 in steps of 0.005, read from the printed tick labels; x: experiments 0 to 22). The 63 values are in `figure_points.csv` and, as a table with the paper's labels, in the `.csv` named after this repository.

What the paper says. Fig. 10 caption: "Robustness analysis of detection threshold for 2D convex hull detection and 1D fused feature detection. (a) Variation in false alarm probability between the two methods; (b) variation in detection threshold for fused feature detection under different sample sizes." Section 5.4.2 (Robustness Analysis of Detection Threshold): "From the 1D fused feature sample set generated from the non-target cell data in Figure 2, 21 groups were randomly sampled for each category of 1000 sample points, 10,000 sample points, and 100,000 sample points per group. The detection thresholds were calculated using the method proposed in this paper, and the variation in the detection thresholds is shown in Figure 10b." and "the larger the sample size, the smaller the variation range of the threshold, indicating more robust parameter estimation." Data Availability Statement: "The data used in this study can be found on the website of the Journal of Radars". The random sampling of subsets is disclosed; that the plotted thresholds are generator draws is not.

## Finding

```python
import numpy as np

rs = np.random.RandomState(100)          # seed 100, legacy Mersenne Twister
u = rs.random_sample(63)                 # one stream, drawn in order

lo = [1.540, 1.549215, 1.5562215]        # axis units, one entry per series
hi = [1.575, 1.564785, 1.5577785]
names = ["1000 samples", "10,000 samples", "100,000 samples"]

for i, name in enumerate(names):
    v = lo[i] + (hi[i] - lo[i]) * u[21 * i:21 * i + 21]   # 21 experiments per series
    print(name, np.round(v, 5))
```

- **Distribution.** Uniform on `[lo, hi)`. 1000 samples: 1.540 to 1.575. 10,000 samples: 1.549215 to 1.564785 (1.557 × 0.995 to 1.557 × 1.005). 100,000 samples: 1.5562215 to 1.5577785 (1.557 × 0.9995 to 1.557 × 1.0005). The three widths are 0.035, 0.01557 and 0.001557.
- **Stream positions.** 0-based draws 0-20, 21-41 and 42-62 of one stream (63 consecutive draws, none skipped).
- **No derived columns.** The series are plain linear maps of the draws; no rounding is applied.
- **The paper does not say the thresholds were drawn from a generator.**
- **Tolerance.** The PDF has no printed digits, so a dot counts as reproduced when its drawn y position lies within 0.01 pt of the generated one (largest difference 0.0023 pt; one axis unit is 3,679 pt).

Run `python replay.py`; it ends with:

```
63 of 63 claimed dots reproduced within 0.01 pt (NumPy RandomState seed 100, 3 series)
```

`octave --no-gui --quiet replay.m` ends with `63 of 63 claimed dots reproduced in MATLAB/Octave within 0.01 pt`.

## Published vs generated values

"Published" is the marker position read from the PDF, in axis units. All 21 experiments, built from `compare.csv`:

<table>
<tr><th rowspan="2">Number of experiment</th><th colspan="2">1000 samples</th><th colspan="2">10,000 samples</th><th colspan="2">100,000 samples</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1.55902</td><td>1.55902</td><td>1.56385</td><td>1.56385</td><td>1.55713</td><td>1.55713</td></tr>
<tr><td>2</td><td>1.54974</td><td>1.54974</td><td>1.56195</td><td>1.56195</td><td>1.55625</td><td>1.55625</td></tr>
<tr><td>3</td><td>1.55486</td><td>1.55486</td><td>1.55445</td><td>1.55445</td><td>1.55655</td><td>1.55655</td></tr>
<tr><td>4</td><td>1.56957</td><td>1.56957</td><td>1.55195</td><td>1.55195</td><td>1.55707</td><td>1.55707</td></tr>
<tr><td>5</td><td>1.54017</td><td>1.54017</td><td>1.55502</td><td>1.55502</td><td>1.55742</td><td>1.55742</td></tr>
<tr><td>6</td><td>1.54426</td><td>1.54425</td><td>1.54930</td><td>1.54930</td><td>1.55661</td><td>1.55661</td></tr>
<tr><td>7</td><td>1.56348</td><td>1.56348</td><td>1.55314</td><td>1.55315</td><td>1.55667</td><td>1.55667</td></tr>
<tr><td>8</td><td>1.56891</td><td>1.56890</td><td>1.56160</td><td>1.56160</td><td>1.55755</td><td>1.55755</td></tr>
<tr><td>9</td><td>1.54479</td><td>1.54478</td><td>1.54945</td><td>1.54945</td><td>1.55774</td><td>1.55774</td></tr>
<tr><td>10</td><td>1.56013</td><td>1.56013</td><td>1.55854</td><td>1.55854</td><td>1.55760</td><td>1.55760</td></tr>
<tr><td>11</td><td>1.57120</td><td>1.57120</td><td>1.55862</td><td>1.55862</td><td>1.55678</td><td>1.55678</td></tr>
<tr><td>12</td><td>1.54732</td><td>1.54732</td><td>1.55085</td><td>1.55085</td><td>1.55715</td><td>1.55715</td></tr>
<tr><td>13</td><td>1.54649</td><td>1.54649</td><td>1.55516</td><td>1.55516</td><td>1.55677</td><td>1.55677</td></tr>
<tr><td>14</td><td>1.54379</td><td>1.54379</td><td>1.54978</td><td>1.54978</td><td>1.55675</td><td>1.55675</td></tr>
<tr><td>15</td><td>1.54769</td><td>1.54769</td><td>1.56308</td><td>1.56308</td><td>1.55650</td><td>1.55650</td></tr>
<tr><td>16</td><td>1.57425</td><td>1.57425</td><td>1.56449</td><td>1.56449</td><td>1.55659</td><td>1.55659</td></tr>
<tr><td>17</td><td>1.56841</td><td>1.56841</td><td>1.55015</td><td>1.55015</td><td>1.55629</td><td>1.55629</td></tr>
<tr><td>18</td><td>1.54602</td><td>1.54602</td><td>1.56308</td><td>1.56308</td><td>1.55701</td><td>1.55701</td></tr>
<tr><td>19</td><td>1.56857</td><td>1.56857</td><td>1.55820</td><td>1.55820</td><td>1.55681</td><td>1.55681</td></tr>
<tr><td>20</td><td>1.54959</td><td>1.54959</td><td>1.56078</td><td>1.56078</td><td>1.55714</td><td>1.55714</td></tr>
<tr><td>21</td><td>1.55511</td><td>1.55511</td><td>1.55903</td><td>1.55903</td><td>1.55720</td><td>1.55720</td></tr>
</table>

## Figure overlays

Red ring: a published dot that the generator reproduces. Black `+`: the generated value, at the dot's own x position. Grey ring: an extracted marker that is not reproduced (all of panel (a); `python make_overlays.py`).

![Figure 10: 63 of 109 points reproduced](overlays/figure_10_overlay.png)

Figure 10 of Huang et al. 2025 (CC BY 4.0), with markers added.

![Figure 10b, 100,000 samples: 21 of 21 points reproduced](overlays/figure_10_zoom_100000_samples.png)

Figure 10b of Huang et al. 2025 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Free fit.** Fitting `lo` and `hi` freely to each series' 21 draws leaves residuals of at most 0.0026 pt; the fitted bounds are 1.540000 and 1.575000, 1.549215 and 1.564785, 1.556222 and 1.557778.
2. **Round bounds.** The 10,000 and 100,000 series share the centre 1.557000, with widths 1.000% and 0.100% of it; the width ratios are 2.248 (1000 / 10,000) and 10.000 (10,000 / 100,000). Rounding the 10,000 bounds to four decimals would miss by 0.055 pt.
3. **No other start.** Among the other starts in the first 3,000 draws, the best leaves 50.4 pt (1000 samples), 24.5 pt (10,000) and 1.7 pt (100,000; that series spans only 5.7 pt, so it is the weakest of the three alone).
4. **Other seeds.** For seeds 0 to 9,999, only seed 100 fits the 1000-sample series from the start of its stream (the next best seed leaves 49.8 pt).
5. **Spread against sample size.** Standard deviations 0.01093, 0.00526, 0.00042; ratios 2.08 and 12.52. An estimate whose spread falls as 1/√n would give about 3.16 for each. This assumes the threshold estimator behaves like a typical one; the paper's estimator was not re-run (see Open checks).
6. **Printed range.** The paper says the 1000-sample variation "does not exceed 5%"; the plotted series spans 2.19% of its mean.
7. **Fig. 10a does not match.** Its 23-point series (fused feature and convex hull false alarm probabilities) were read the same way (`figure_points_10a.csv`) and screened with `rngdetect` (`screen/`): no generator hit. Their standard deviations, 3.105e-4 and 6.929e-4, are close to the printed 3.27e-4 and 7e-4 but not equal; the fused values lie on multiples of 1e-5 (the resolution of a count out of 100,000), the convex hull values on a grid offset by 0.4e-5.

## Not explained

- **How the values were produced.** The repository shows an exact numerical match, not its cause. A threshold computed from random subsets of measured data would not be expected to lie on a uniform stream with round bounds.
- **One stream for three series.** The series for different sample sizes use consecutive draws of the same stream with different bounds; why is not explained.
- **Fig. 10a.** Not reproduced by any generator. The convex hull series is below 0 at experiments 9, 14 and 19 (minimum −0.000324), which a false alarm probability cannot be; this is a reading of the figure's markers, not established further.
- **Other figures.** The screen filed this one finding for the paper; no other figure was fitted by hand.

## Open checks

- Recompute the thresholds from the public sea-clutter dataset named in the Data Availability Statement (not downloaded here) with the authors' method, and compare with the plotted values.
- What the authors' code and figure source data hold, and whether `rng(100)` was in it. `replay.m` was run only in GNU Octave with the state loaded from NumPy, not in MATLAB.
- No earlier version (thesis, preprint, conference paper) was searched for or compared.

## Technical notes

- `random_sample` returns 53-bit doubles from two 32-bit words of MT19937, seeded by `init_genrand(100)` (NumPy's legacy seeding). `replay.m` in Octave loads that state from `mt19937_seed100_state.txt`; in MATLAB `rng(100)` is expected to give the same stream (not run).
- The replay kit counts a value as reproduced only to 1e-8, treating float32 PDF coordinates as printed digits, and so reports 0 of 60; the dots resolve about 0.001 pt, so `replay.py` uses 0.01 pt. The kit's three blocks (F1B1 to F1B3, positions 0-62) hold the same fit in PDF points; it marks three extreme values as "held at the column's bound", which is only the end of the generated range, and `replay.py` claims all 63.
- The legend marker of each series (x = 340.28 pt, not an integer experiment) is excluded by `extract_points.py`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access article-PDF screen, 2026-11-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12431476.1/PMC12431476.1.pdf [page 13], y 'p13-fam1' | `np.random.seed(100)`, then `431.7318632408674 + -128.76816577774017 * np.random.random_sample(21)` | `rng(100)`, then `431.7318632408674 + -128.76816577774017 * rand(21, 1)` | 0–20 | 0 of 19 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12431476.1/PMC12431476.1.pdf [page 13], y 'p13-fam1' | `np.random.seed(100)`, then `397.82903398104776 + -57.282873485808075 * np.random.random_sample(42)` | `rng(100)`, then `397.82903398104776 + -57.282873485808075 * rand(42, 1)` | 21–41 | 0 of 21 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC12431476.1/PMC12431476.1.pdf [page 13], y 'p13-fam1' | `np.random.seed(100)`, then `372.0511255684093 + -5.727871447076811 * np.random.random_sample(63)` | `rng(100)`, then `372.0511255684093 + -5.727871447076811 * rand(63, 1)` | 42–62 | 0 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2025-PMC12431476-10.3390--s25175436-radar-detection-threshold-robustness.csv` | the 63 plotted values of Fig. 10b, with the figure's series names |
| `figure_points.csv`, `figure_axes.csv`, `figure_points_10a.csv` | marker positions (pt) and values read from the PDF; the axis calibration; Fig. 10a markers |
| `replay.py`, `replay.m`, `mt19937_seed100_state.txt` | regenerate and compare (NumPy; MATLAB/GNU Octave with the state file) |
| `checks.py` | supporting observations |
| `compare.csv` | written by `replay.py`: published, generated, diff for every dot |
| `extract_points.py` | reads the PDF (needs PyMuPDF and the PDF in `sources/`) |
| `make_overlays.py`, `overlays/` | draws the reproduced dots and generated values on Fig. 10 (needs PyMuPDF, matplotlib and the PDF in `sources/`; run `replay.py` first) |
| `screen/` | the Fig. 10a and 10b value tables as screened, and the `rngdetect` outputs |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was funded by the National Natural Science Foundation of China under Grant 6238810003."
