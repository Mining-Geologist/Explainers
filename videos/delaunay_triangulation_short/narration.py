FORMAT="short"
MAX_DURATION=180
NARRATION={
    "S1_Problem": [
        "Both meshes connect exactly the same points. But one is full of long, narrow triangles, while the other distributes its edges much more evenly. What rule makes the difference?",
        "Start with these forty-eight scattered points. Connect the outer boundary, divide it into triangles, then insert each remaining point into its containing triangle. This is a valid mesh. Nothing crosses. But look at those tiny angles."
    ],
    "S2_Flip": [
        "Zoom into four points. Draw the unique circle through three corners of the first triangle. The fourth point lies inside that circle. This is precisely the configuration Delaunay triangulation forbids.",
        "The two triangles share a diagonal. Remove that edge, and connect the two opposite corners instead. The quadrilateral stays exactly the same, but its triangles change. The new circumcircles no longer contain the other point.",
        "Here's the geometric shortcut. If the sum of the two angles opposite an interior edge exceeds one hundred and eighty degrees, that edge is illegal. Flip it. The smaller angles of this local configuration improve."
    ],
    "S3_Repair": [
        "Now apply the rule to the entire mesh. Highlight an illegal edge in red, replace it with a gold diagonal, then check the neighboring triangles again. These are actual computed edge flips, not hand-drawn changes.",
        "One hundred and one flips later, every triangle passes the empty circumcircle test. Among triangulations of the same planar points, Delaunay maximizes the smallest angle. That doesn't mean every triangle is perfect; the original point distribution still matters."
    ],
    "S4_Terrain": [
        "Give each of these points a height, keeping its horizontal position and triangle connections unchanged. Tilt the camera, and the two-dimensional triangulation becomes a three-dimensional terrain surface.",
        "Now any position inside a triangle can be interpolated from its three corner heights. This is why Delaunay triangulation is so useful for terrain modeling and many other geometry problems. The points never moved horizontally. All we changed was how they connect."
    ]
}
SCENE_ORDER=list(NARRATION)
