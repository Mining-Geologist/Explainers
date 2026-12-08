# How Math Separates Scattered Points into 3D Surfaces

## S1_Problem

These blue and gold points are scattered through three-dimensional space. Can you separate the two colors with a single surface? Try a flat plane. Several points end up on the wrong side. Rotating the plane does not solve this particular example.

Instead of drawing a complicated surface by hand, assign every blue point minus one and every gold point plus one. What if we could assign a number to every location between them? Then the place where that number changes sign would separate the two groups.

## S2_Basis

First, imagine one sample in a simpler, one-dimensional world. Center a Gaussian bell on it. Its influence is strongest at the center and decreases smoothly with distance. In three dimensions the same function spreads equally in every direction.

Now add a second sample with the opposite sign. Give each bell a weight and add the two curves. At some location their contributions cancel. The sum crosses zero. That crossing is the simplest possible implicit boundary.

For our scattered points we do exactly the same thing in three dimensions. Every sample has its own bell. We solve one system of equations to choose the weights so the sum matches the specified value at every sample.

## S3_Field

Now evaluate the weighted sum throughout a three-dimensional grid. This slice reveals the invisible field. Blue means negative, gold means positive, and white lies near zero. Sweep the slice through the volume to see how the numbers change.

Imagine connecting every location with exactly the same field value. That is an isosurface. Change the chosen value and watch the surface move. Negative values and positive values trace different surfaces.

## S4_Reveal

Set that value to zero. We extract the crossing points between grid samples and connect them into triangles. Here is the resulting surface, separating both groups without a flat plane. The surface is an interpolation, not a uniquely determined truth. Different kernels and samples can change its shape. That's the power of implicit modeling: define a field, and let the geometry emerge.

Original example: 50 Gaussian RBF constraints, exact interpolation, infeasible linear separator, 25³ grid; specialized grid-edge extraction, not general marching cubes. Sources: https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.RBFInterpolator.html ; https://www.paulbourke.org/geometry/polygonise/
