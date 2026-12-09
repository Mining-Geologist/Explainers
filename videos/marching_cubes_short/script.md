# Marching Cubes: How Numbers Become 3D Surfaces

## S1_Field

That smooth three-dimensional shape is hiding inside a grid of numbers. But the computer was never given a surface. How can it discover one from the numbers alone? Watch this slice move through the grid.

Gold means the field is positive. Blue means negative. We want the boundary where the value equals zero. Instead of searching the entire volume at once, zoom into a single tiny cube.

## S2_Cube

Each cube has eight corners. For our zero threshold, gold corners are inside and blue corners are outside. If every corner has the same sign, this cube contributes no triangles. But here, one gold corner touches three blue corners.

Along an edge from plus one to minus three, zero is a quarter of the way across. We estimate that crossing by linear interpolation, instead of always choosing the midpoint.

Do the same on the other crossing edges. Join the three points and a triangle appears inside the cube. With two adjacent positive corners, the surface patch has four vertices and becomes two triangles.

## S3_March

Eight corners, each with two possible signs, gives two hundred and fifty-six sign patterns. The original marching cubes algorithm uses a lookup table to decide how to connect the edge crossings. Some ambiguous configurations need special treatment.

Now repeat this process across the entire grid. Cubes with no sign change are skipped. The others contribute small patches. Neighboring cubes share their edge crossings, so the patches connect. Watch the hidden shape emerge one layer at a time.

## S4_Reveal

Here is the complete torus, extracted from a grid just twelve cubes wide. Seven hundred and twenty triangles. Double the resolution along each axis, and the mesh becomes much finer: two thousand nine hundred and forty-four triangles in this example.

The surface is still an approximation of the underlying field, but the geometry becomes more detailed. This is the idea behind marching cubes, used to turn volume data into three-dimensional meshes. We started with nothing but numbers. Now we have a surface.

Original numerical torus: f(x,y,z)=0.36²−((sqrt(x²+y²)−0.72)²+z²). Case connectivity generated for unambiguous cells only; ambiguous configurations rejected. Source: https://doi.org/10.1145/37402.37422
