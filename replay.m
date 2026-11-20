% Regenerate the 63 plotted dots of Fig. 10b (page 13) of "Radar Target Detection Based on Linear
% Fusion of Two Features" (Sensors 25(17), 5436, 2025) and compare them with the published values.
% Runs in MATLAB and GNU Octave: MATLAB's rng(100) stream is NumPy's RandomState(100); Octave loads
% that state from mt19937_seed100_state.txt (624 words, then 1).
%
% The published values are the dot positions read off the article PDF, in axis units, written to the
% wide table <name>.csv by extract_points.py (7 decimals).  A dot is reproduced when it lies within
% 0.01 pt (1 pt = 2.718e-4 axis units) of the generated value.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed100_state.txt'));
else
  rng(100);
end
u = rand(21, 3);                       % one stream, drawn in order: column 1 = draws 1-21, and so on

lo = [1.540, 1.549215, 1.5562215];     % per series: 1000, 10,000 and 100,000 samples
hi = [1.575, 1.564785, 1.5577785];
g = lo + (hi - lo) .* u;               % generated thresholds, 21 experiments x 3 series

T = dlmread('Sensors-2025-PMC12431476-10.3390--s25175436-radar-detection-threshold-robustness.csv', ',', 1, 0);
pub = T(:, 2:4);
tol = 0.01 * 2.718080673e-04;          % 0.01 pt in axis units
k = abs(pub - g) <= tol;
names = {'1000 samples', '10,000 samples', '100,000 samples'};
for s = 1:3
  fprintf('%s: %d of 21 dots reproduced\n', names{s}, nnz(k(:, s)));
end
fprintf('%d of %d claimed dots reproduced in MATLAB/Octave within 0.01 pt\n', nnz(k), numel(k));
