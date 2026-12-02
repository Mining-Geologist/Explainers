# Normal-score transformation — vertical explainer

Native 9:16 composition, no cropping. Four scenes; target 100–135 seconds, strict maximum 180 seconds. Short captions inside safe area and full narration in SRT. Synthetic, distinct, equal-weight gold assays. Sorted rank midpoint p=(i-0.5)/N, score Phi^-1(p). Quantile mapping preserves rank but does not imply joint Gaussianity. Weighted CDFs, tied grades and tail extrapolation require deliberate treatment. Histograms are probability mass per bin; Gaussian reference is density multiplied by bin width 0.5. Finite quantile samples have mean near zero and variance close to, not exactly, one. Keep lookup for inverse mapping. All values are computed in model.py using NormalDist and NumPy.

Source: Pyrcz and Deutsch, [Transforming Data to a Gaussian Distribution](https://geostatisticslessons.com/lessons/normalscore).

Render via existing action, topic normal_score_short, quality h, Kokoro. Format auto-selected from narration metadata. No publishing.
