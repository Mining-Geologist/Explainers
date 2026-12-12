# Where gold could be

A 9 minute 26.62 second explanation of sequential Gaussian simulation on a synthetic horizontal slice. From point samples to a conditional ensemble, the film follows A, B and two unmeasured nodes. The physical extent is 240 by 160 m. The heights of columns in perspective scenes encode values for visibility. All simulation is at points in two spatial dimensions.

## Rebuild

Use Python 3.12, g++, libGL, libEGL, DejaVu fonts and FFmpeg on Linux. Run from this directory. The model is independent of the renderer.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install -r requirements.txt
python model.py data
g++ -std=c++17 -shared -O3 -fPIC depth.cpp -o depth.so
python render.py preview frames 1600
python render.py clip test.mp4 960 12 335 360
python render.py chunk picture.mp4 3840 0 1
python verify.py picture.mp4
```

The clip arguments are width, frame rate, first second and exclusive final second. The independent sgs-film.yml workflow renders 20 intervals at native 3840 × 2160 and verifies the picture stream after joining. The script and cue times are included. Voice recordings stay out of version control. To attach the finished narration from the companion archive, run the following command with the picture and narration in the same directory.

```bash
ffmpeg -i picture.mp4 -i Narration.m4a -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart Where-Gold-Could-Be.mp4
```

Script.md gives the chapter starts and spoken text. SGS.srt contains sentence cues derived from speech pauses and timing estimates. sound.py is for rebuilding the timing from the original 24 numbered takes, if available. The supplied timing.json is sufficient for rendering.

## Reproduce the calculations

The tiny teaching dataset and the first two locations were chosen to make a global example hand-solvable. The seeds 100 through 299 all count. The opening deliberately contrasts seeds 102 and 100. The two displayed maps alone do not estimate frequency.

1. Read data/samples.csv. Rank the 20 equal-weight distinct grades and use p = (rank − 0.5)/20. Evaluate the inverse standard normal CDF. For A, p = 0.825. For B, p = 0.925. The population model assumes a stationary zero mean and unit variance in normal-score space. A rank transform alone cannot establish joint Gaussianity.
2. data/pairs.csv contains all 190 distinct pairs. The first populated lag includes distances from 25 through less than 35 m. For each lag, average 0.5 times the squared score difference, at the mean distance. The fit uses all 94 pairs below 105 m. Compare data/experimental.csv and data/fit.csv. For each candidate R use u = min(h/R, 1), γ = 1.5u − 0.5u³, and C = 1 − γ. Minimize Σ Nᵢ(γᵢ − γ(hᵢ))² / Σ Nᵢ among seven choices. R = 50 m. The sparse sample layout cannot reliably resolve anisotropy, the nugget or the curve near zero.
3. At Q, A and B are 20 m away and 40 m apart. K has diagonal 1 and off-diagonal 0.056. Each right-hand side entry is 0.432. The other 18 observations have zero covariance with this entire group. The two weights equal 0.432/1.056. Use m = wᵀz and v = 1 − wᵀc. With the first uniform in data/seed102.csv, z(Q) = m + √v Φ⁻¹(U) = 1.8555459974.
4. P is 10 m north of Q. Each sample covariance is C(√500) = 0.3739009663. Put w = C(√500)/1.056. Before Q, m₀ = w(zA + zB) and v₀ = 1 − 2w C(√500). The residual covariance d = 0.704 − 2w × 0.432. Update m₀ by adding d/v(Q) times the surprise z(Q) − m(Q). Subtract d²/v(Q) from v₀. Draw with the second uniform. The result is 1.3650644596.
5. All later locations use all earlier scores and all observations. For speed model.py conditions jointly on observations, reorders the conditional covariance along the path and uses its lower Cholesky factor. In row i, the diagonal is the conditional standard deviation. The contributions from earlier columns plus the hard-data mean give the conditional mean. This is the Gaussian chain rule. Every step of seed 102 is cross-checked against a fresh direct simple kriging solve. No local search approximation is used. Q and P are fixed first. NumPy PCG64 shuffles the other 403 indices before generating 405 independent uniform variates per seed.
6. Interpolate grade linearly between score knots. Below the first score use 0.08 Φ(z)/0.025. Above the last use 5.8 + 1.2(z − zmax). These are illustrative tail assumptions. The mean after back transformation and transformed kriging mean differ. Use full precision before rounding. Displayed approximations can differ by one unit in the last printed digit.
7. All 4,000 hard-data checks pass. At Q, 111 of 200 grades meet or exceed 2 g/t. In 110 of 200 fields, A and B connect via four-neighbour paths at that threshold. This event can involve any grid point. It is not the event at Q. The observed proportion 0.55 has an approximate Monte Carlo standard error of 0.035 under this fixed model. It excludes model choice and parameter uncertainty.

The CSV files and all.npz use zero-based node indices with x varying fastest, starting at (0,0). The arrays paths, uniform, eps, means and sds have shape (200,405) in visit order. scores and gold have shape (200,425) in grid order. xy contains node coordinates in metres. covariance is the unconditional grid covariance. See data/outcomes.csv for individual connectivity and data/ensemble.csv for local summary statistics. All grades are in grams per tonne. This is a synthetic illustration at point support, with no inference about recoverable tonnage.

## Further reading

- [Transforming Data to a Gaussian Distribution](https://geostatisticslessons.com/lessons/normalscore)
- [The Sill of the Variogram](https://geostatisticslessons.com/pdfs/sillofvariogram.pdf)
- [Multigaussian methods and sequential Gaussian simulation](https://geostatisticslessons.com/pdfs/multigaussian.pdf)
- Deutsch and Journel, GSLIB, second edition, 1998.
