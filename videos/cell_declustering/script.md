# Cell declustering — one occupied cell, one vote

An original visual-first explanation for students and resource geologists. Six scenes, ~5–7 minutes. Same Manim/Kokoro framework as the other videos.

## Visual plan
1. Reveal 16 scattered assays, then 20 infill assays in a high-grade cluster. Raw mean rises.
2. Build 3 m cells, zoom into a 12-sample cell and a singleton, split equal cell weights.
3. Translate a grid continuously and recalculate rings at each frame; display 25 origin weight vectors and their average.
4. Sweep cell sizes, show limiting cases and animate a real sensitivity curve on log cell-size axis.
5. Transform the actual weighted histogram, compare global means and show no sample is deleted.
6. Extend to a small separate 3D example with projected voxel geometry, rotating view, and exact weights.

## Numerical contract
All data are synthetic and are defined in model.py. 36 point observations in a 12 m x 12 m plan; 20 high-grade clustered observations and 16 wider-spaced lower-grade observations. Grade colour unchanged; ring area proportional to normalized sample weight. Equal total weight per occupied cell; each sample receives 1/(Nocc * ncell). Empty cells do not receive weight. Half-open boundaries via floor. At 3 m and origin zero, 15 occupied cells and mean 2.733333 g/t. For the sensitivity study, use 25 deterministic origin offsets (5 by 5 equally spaced across a cell); average normalized weights, not unnormalized counts. Raw mean 4.697222 g/t; at illustrative 3 m average 2.791592 g/t; high-grade cluster weight 55.56% -> 16.02%. This size is near a low region, not the exact numerical minimum or a universal selection rule. The coarse-grid illustration uses one fixed origin to demonstrate the limiting case; the sensitivity curve averages origins at every size. 25 offsets are for pedagogy, not convergence; use many offsets and verify stability in real work. 3D scene uses a separate seven-sample dataset, 2 m cubes, four occupied cells, four clustered samples in one cell. Equal cell volume in this example. The projected visuals are actual 3D geometry mapped to Cairo coordinates, not an OpenGL camera.

## Method references
- [Cell Declustering Parameter Selection](https://geostatisticslessons.com/lessons/celldeclustering), Geostatistics Lessons.
- [Declustering to Correct Sampling Bias](https://geostatsguy.github.io/GeostatsPyDemos_Book/GeostatsPy_declustering.html), Michael Pyrcz.
- Isaaks and Srivastava (1989), An Introduction to Applied Geostatistics.

## Render and test
Run python -m videos.cell_declustering.model for numerical assertions. GitHub Actions topic cell_declustering, quality m or h, Kokoro narration.
