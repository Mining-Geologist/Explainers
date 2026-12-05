# DBSCAN: find density, not centers

## S1_Challenge

Can a clustering algorithm find these two curved groups without knowing their shapes? Imagine that each dot is a data point, and nobody tells us which points belong together.

K-means assigns points to their nearest center. Watch the colors settle as the centers move. It cuts across both crescents, and even assigns the isolated points to a cluster.

What if instead of asking which center is closest, we ask whether nearby points form a dense, connected region?

## S2_Density

Draw a small circle around a point. Its radius is called epsilon. Count all the points inside, including the center point itself. Here there are three.

We choose three as the minimum number of points. That makes this a core point. Now move the circle to an endpoint. It contains only two points, so it cannot start expanding a cluster.

But that endpoint lies next to a core point, so it can join the cluster as a border point. An isolated point has no core neighbor. That makes it noise.

## S3_Expand

Start from a core point. Color every point in its neighborhood. Then move the circle to another connected core point, and repeat. Notice how the blue cluster bends around the curve.

Once there are no more connected core points, start a new cluster from an unassigned core point. The gold region grows in the same way, without crossing the gap.

## S4_Result

The result is two curved clusters, plus three noise points. We never specified the number of clusters. This is DBSCAN, density based spatial clustering of applications with noise.

But the radius matters. Too small, and even these clusters disappear. Too large, and the two groups merge. DBSCAN works best when the neighborhood settings suit the density of the data.

Original synthetic two moons, 33 points. Euclidean radius .26, min_samples=3 including self. Model computes Lloyd iterations and DBSCAN queue expansion with assertions. Noise is parameter-dependent, and different densities may require alternatives. Source: https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html
