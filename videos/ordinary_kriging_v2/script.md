# Ordinary kriging V2 — visual-first 3D example

Audience: students and technical practitioners. Original synthetic example, not an uploaded paper. The original V1 remains unchanged.

## Visual plan
1. Four drillholes, 12 assays, projected 3D view rotates; target cube marks a point.
2. IDW connections and per-hole weights, then clustered observations.
3. Exponential covariance decay and anisotropic equal-correlation ellipsoid.
4. Covariance network turns into matrix and target vector; contrast grouped weights.
5. All twelve actual signed weights contribute to target point.
6. Animated target and computed horizontal point-estimate slice, tilted to plan view.
7. Same slice transforms into model-based variance; target variance and SD.
8. Return to deposit, distinguish point and block estimation and practical caveats.

## Calculation and assumptions
The numerical model is isolated in model.py and uses actual 3D coordinates in metres. C(h)=exp(-sqrt((hx/4)^2+(hy/3)^2+(hz/2)^2)) with variance 1 (g/t)^2, zero nugget, stationary unknown constant mean. These parameters are synthetic; no fitted variogram is claimed. Solve the augmented ordinary-kriging covariance system with NumPy. IDW uses Euclidean distance and power two. 4.488706542 g/t predicted grade, 0.691752715 (g/t)^2 variance, 3.949410168 g/t IDW. Grid is 16 x 16 point predictions at z=-3; not block averages. Colour scale for grade is 0–8 g/t and for variance 0–1+ (g/t)^2 (saturates above 1). Sample markers show true positions, not cell-centre predictions. Exact observations are honored at sample locations; grid display is discretized. Negative weights are not negative grades. Camera-like rotations use deterministic projections of real 3D coordinates into Manim Cairo, not an OpenGL 3D camera; the ellipsoid uses three principal cross-sections.

## Sources for methodology
- Isaaks & Srivastava (1989), An Introduction to Applied Geostatistics, Oxford University Press.
- Goovaerts (1997), Geostatistics for Natural Resources Evaluation, Oxford University Press.
- See also the original ordinary_kriging storyboard.

## Render
Use topic ordinary_kriging_v2, quality m, narration kokoro, voice am_michael.
Run the numerical assertions independently with python -m videos.ordinary_kriging_v2.model.
