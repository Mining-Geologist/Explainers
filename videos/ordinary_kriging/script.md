# Ordinary kriging — information in the spaces between samples

**Audience:** students and technical professionals with basic algebra. **Target:** approximately 5–7 minutes. This is an original concept explainer, not a summary of a particular uploaded paper.

## Storyboard

| Scene | Teaching purpose |
| --- | --- |
| S1 | Introduce three gold assays and an unsampled target |
| S2 | Compare the mean and inverse-distance-squared weighting; reveal clustering |
| S3 | Build experimental semivariogram intuition and show a chosen exponential model |
| S4 | Turn spatial distances into a sample covariance matrix and target vector |
| S5 | Explain unknown constant mean, unbiasedness and minimum-variance weights |
| S6 | Compute the prediction, compare with IDW, and animate movement across the transect |
| S7 | Calculate and visualize kriging variance, distinguishing it from observed error |
| S8 | Connect the simplified point estimate to real resource estimation |

## Color ledger
Blue: observations and sample geometry. Yellow: target and estimated grade. Teal: weights / continuity and constraint. Purple: covariance and uncertainty. Orange: IDW baseline.

## Numerical contract
Synthetic positions 0, 1 and 8 metres, grades 1, 2 and 8 g/t, target 4 metres. Isotropic exponential covariance C(h)=exp(-|h|/4), sill 1 (g/t)^2, zero nugget, scale 4 m (not a finite range). Solve [C 1; 1^T 0][w; mu]=[c; 1] using NumPy. Weights: 0.08737412, 0.48552097, 0.42710490. Estimate 4.47525530 g/t. IDW power 2: 3.32352941 g/t. Variance: C(0)-w^T c-mu=0.73681103 (g/t)^2. Displayed rounding is illustrative; calculations use full precision. Do not infer the spatial model from only three observations. The prediction is not known ground truth.

## Sources
- Geostatistics Lessons, [Kriging Weights in the Presence of Redundant Data](https://geostatisticslessons.com/lessons/krigingweights).
- Geostatistics Lessons, [The Sill of the Variogram](https://geostatisticslessons.com/lessons/sillofvariogram).
- Isaaks and Srivastava (1989), *An Introduction to Applied Geostatistics*, Oxford University Press.
- Michael Pyrcz, [Simple and Ordinary Kriging — Applied Geostatistics in Python](https://geostatsguy.github.io/GeostatsPyDemos_Book/GeostatsPy_kriging.html).

## Render
Existing Render explainer video action, topic ordinary_kriging, quality m, narration kokoro.
