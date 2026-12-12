# Beneath the collars  |  Scientific and animation review

This is an educational reconstruction of a synthetic gold deposit. Values in the film are rounded for reading. The exported tables and arrays retain the precision used for calculations.

## What changed since V2

The baseline is [the archived production](https://github.com/Mining-Geologist/Explainers/actions/runs/48448704636) and [its source](https://github.com/Mining-Geologist/Explainers/tree/a0fce7db52225cbc5d4c95a5aec9ab12b42574e1/videos/mining_geologist_pipeline_v2). V3 reads the four archived observation tables directly. No hidden geological truth or regenerated grade realization enters the reconstruction.

| Test | Finding and action |
|---|---|
| Trajectories | Retained V2's valid integrated minimum curvature. X east, Y north, Z up. Azimuth clockwise from north and downward dip negative. Tangents are (sin A cos D, cos A cos D, sin D). The arc uses the angle between them in radians. As the angle approaches zero the ratio factor tends to one. All survey-station positions agree with evaluations at their measured depths to within 10⁻¹⁰ m. |
| Cover | V2 picked a constant 16 m depth. All 25 logs happen to have that cover length. V3 reads the actual end of each cover interval and evaluates the trajectory there. The synthetic roof passes through every collar. Including collar coordinates in the roof lattice also places them directly on the triangulation. |
| Closed solids | Reversing all four vertices of a basal quad had switched its diagonal relative to the top of the underlying solid. The shared contact now has one diagonal with opposite winding. The exported watertight cover and pre-intrusion host total 21,122,640 m³. The host is the volume before inserting the intrusion. Do not add the intrusion volume to this total. |
| Intrusion | Retained the order-3 spheroidal kernel. Of 375 sites, 20 are observed contacts. Interior and exterior signs, including boundary anchors, constrain the reconstruction. An anchor is an assumption. It is not a drill intercept. The 180 m practical range gives one enclosed positive component. Maximum absolute residual is 0.001262 with 10⁻⁵ diagonal regularization. |
| Surface | The zero contour has 2,340 triangles and encloses 828,749.46 m³ as in V2. It has one watertight body, positive volume and Euler characteristic 2. The detail shot uses a real one-triangle cell. Replay groups the extracted triangles by cell. |
| Assays | A 1 m polyline approximation to each arc intersects the extracted mesh. Lengths use measured depth. DH13 enters the reconstructed domain at 80.718 m, distinct from the logged contact. Three pieces give 2.029 g/t over the next 5 m. All clipped lengths reconcile with composite lengths. All 129 composite grades agree with V2. The ten short tails are exported separately by length in the same table and excluded from estimation. |
| Variography | Removed the forced 0.0001 lower nugget bound. The clean synthetic data fit a nugget effectively equal to zero. A drawn jump would misrepresent this fit. The spherical model has sill 0.13820 (g/t)² and range 57.78 m. The change to any block grade from V2 is below 0.00093 g/t. |
| Support and kriging | A 14 m parent is retained when its centre is inside. The 302 parents total 828,688 m³. Close aggregate agreement is coincidental and does not imply locally accurate boundaries. Thin seams make parents visible. Calculations use full blocks without subblocking or dilution. |
| Validation | Each of the three directions has twelve bins. The moving slab and both curves share the same bin IDs. Empty means are missing, never set to zero. These swaths compare different supports on the conditioning dataset. They cannot establish out-of-sample performance. |
| Pit | Kept V2's grid and economic assumptions. V3 distinguishes recovered from contained metal and exports both for every step. The 2,764 selected blocks include the same counts as V2. Undiscounted value moves from CAD 218,976,149 to CAD 218,976,523 with the refit. |

## Reproducing the estimates

For order 3 use x = 2.679834 r / R. Form a tangent at x = 0.5 to (1 + x²)⁻¹·⁵ and normalize the tangent and the tail by the tangent's intercept. Use the linear branch below 0.5. The practical range leaves a small positive tail. Solve (K + 10⁻⁵ I) w = d + 1, then evaluate f = −1 + K(query, sites) w. The evolving grid replays these calculations. The range demonstration changes one basis function before returning to the fitted scale.

Use the 119 full composites as point observations at their measured-depth midpoints. For unordered pairs below 120 m, average half the squared grade difference in 12 m bins. Fit the isotropic spherical curve at mean separation, minimizing squared residuals weighted by pair count for bins with at least eight pairs. This is a teaching choice. The example does not infer anisotropy or decluster drilling.

Select twelve nearest composites with up to three per hole. The ordinary system uses sample semivariances Γ, one row and column of ones and a zero lower-right entry. The right side contains sample-to-block means b over eight octant centres and a final 1. Solve Γw + μ1 = b with weights summing to one. The block estimate is the weighted grade sum. Variance is wᵀb + μ minus mean within-block semivariance, including diagonal terms in the discretization. The code checks the constraint and variance at every block. See ordinary.npz for the systems.

Each parent weighs 7,408.8 t at 2.7 t/m³. At CAD 85/g gold, 90% recovery, CAD 15/t milling and CAD 3/t mining, net value per tonne is max(0, grade × 0.90 × 85 − 15) − 3. The 15,912-block context includes waste. Only profitable blocks and their complete upward dependencies need enter the graph. Other blocks have negative value and cannot improve a closure. Each prerequisite arc costs more than the sum of all positive values. The source side of the minimum cut gives the optimum. The code checks the objective and every dependency, then checks prerequisite rank in the bench-down sequence.

The final 2,237,457.6 t of mill feed and 18,240,465.6 t of waste yield 3,693.79 kg recovered gold under those assumptions. The roof uses a centre rule for choosing full parents. The final terrain joins bench floors to the analytical roof. The five-block stencil implies a nominal 45° slope along grid axes and has directional bias. It omits ramps, haulage, capacity, geotechnical design, discounting and scheduling constraints. No mineral resource, reserve or operational plan is implied.

## Picture review

[Storyboard.md](Storyboard.md) maps the sampled V2 frames to all twelve new chapters. The 482-second timeline follows DH13, a contact, a grid cell, a composite and a block across scale changes. Warm gold and cool teal distinguish compared quantities. Signed field, grade and variance have individual scales. The camera uses continuous time, including across production segments. Layers with transparency show the nearest surface of each solid pass. Text and selected markers are projected annotations.

Review covered chapter stills, a full 800 × 450 six-frame-per-second timing render, frame differences around all eleven joins, revised spot renders and a native 4K encoder test. Revisions separated the magnified dogleg from its label, staggered the composite arithmetic, adjusted magnification during close approaches, synchronized swath membership and widened the final orbit. This is sampled visual inspection. The production validator checks every encoded presentation timestamp, track count, size and cadence, then records SHA-256.

## Method references

- [Minimum curvature](https://equinor.github.io/geodetic-engine/stable/user-guide/welltrajectory/minimum-curvature.html)
- [Spheroidal family and practical range](https://www.seequent.com/the-spheroidal-family-of-variograms-explained/)
- [Lewiner marching cubes](https://scikit-image.org/docs/stable/api/skimage.measure.html#skimage.measure.marching_cubes)
- Isaaks and Srivastava, *An Introduction to Applied Geostatistics*, 1989.
