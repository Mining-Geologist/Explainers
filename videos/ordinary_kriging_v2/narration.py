# Narration beats in scene order.
NARRATION = {
    "S1_IntoTheGround": [
        "Imagine looking beneath the ground at a gold deposit. Four drillholes have given us a handful of assays. Blue represents lower grades, and gold represents higher grades. Everything between the observations is still unknown.",
        "Now rotate the view. These are not points on a flat sheet of paper. Each observation has an east, north, and elevation coordinate. The geometry matters in all three dimensions.",
        "At this small cube, three metres below the surface, there is no sample. We will estimate the grade at its centre. The cube marks a location, not a block average. Watch how the estimate emerges from the geometry."
    ],
    "S2_DistanceAndClustering": [
        "First try a familiar idea. Connect each observation to the target and give it a weight inversely proportional to its squared distance. Thicker lines carry more weight. The result is three point nine five grams per tonne.",
        "Now notice the two holes on the left. They are very close to one another. A second measurement there may contain less new information than an equally distant measurement from a different direction.",
        "Distance to the target is useful, but so is distance between the observations. Our estimator should be able to account for both. To do that, we need a model of spatial continuity."
    ],
    "S3_SpatialContinuity": [
        "Imagine moving one sample away from another. In a spatially continuous domain, nearby observations tend to share more information. With our illustrative covariance model, this connection weakens continuously with separation.",
        "Real deposits often have a preferred direction. The same physical distance need not imply the same degree of similarity in every direction. Here we assume four metres of exponential scale in the east direction, three north, and two vertically.",
        "The ellipsoid shows equal modeled correlation: its surface is one scaled distance from the centre, where the covariance is about thirty seven percent of its value at zero distance. These scales are not finite ranges.",
        "We choose this model for teaching. In practice, we estimate directional variograms from many data pairs, fit a permissible model and validate it within geological domains. Twelve synthetic observations cannot establish this model reliably."
    ],
    "S4_Weights": [
        "Return to the target. Every pair of observations has a modeled covariance. We also know the covariance of each observation with the target. Imagine these relationships as a network.",
        "Pack the sample-to-sample relationships into a matrix. Then put the sample-to-target covariances into a vector. The bright off-diagonal cells show observations that are strongly related.",
        "Ordinary kriging searches for weights that add up to one, preserving an unknown constant mean in expectation. Of all linear unbiased estimates, it minimizes the modeled prediction error variance. We add a constraint to the matrix and solve the resulting equations.",
        "Look at what changes. The two clustered holes contribute about forty three percent together, rather than forty nine percent with inverse distance. One hole actually gets a small negative total weight. Negative weights can arise from the spatial configuration; they are not negative gold grades."
    ],
    "S5_BuildEstimate": [
        "Now bring the weighted contributions back into three dimensions. Each sample has its own weight. The thicker connections carry greater absolute influence. Red connections have negative weights; teal connections have positive weights.",
        "Multiply the twelve sample grades by their respective weights, and sum the results. For readability, the contributions are grouped by drillhole. The exact total is four point four nine grams per tonne after rounding.",
        "The target changes colour to reflect that grade. We have estimated a point using the full three dimensional geometry and our anisotropic covariance model. The result is not a measured grade, and a different model could change it."
    ],
    "S6_RevealTheSlice": [
        "But why stop at one location? Move the target across a horizontal plane at three metres depth. The covariance vector changes, and the same kriging equations give us a new estimate at each position.",
        "Repeat that calculation for every little cell in this slice. Each colour is the predicted grade at its cell centre. These are point estimates, not block grades. Notice how spatial continuity connects the observations into a continuous prediction.",
        "Look at it from directly above. The model honors the data at their exact coordinates in this zero nugget example. The grid is a sampled display of that continuous function, so cell centres need not coincide with the observations."
    ],
    "S7_Uncertainty": [
        "Now replace the estimated grade with another output: kriging variance. It is computed from the same covariance model and weights, not directly from the assay values once the model is fixed.",
        "Dark purple marks lower variance, and pale purple marks higher variance. Notice how the regions around observations have lower uncertainty under this model. The gaps between observations tend to have higher uncertainty.",
        "At our target the variance is about zero point six nine in squared grade units. Its square root is about zero point eight three grams per tonne. This is a model-based prediction error standard deviation, not a measured error or a complete assessment of geological uncertainty."
    ],
    "S8_Return": [
        "Return to the original cube. We now have both an estimated grade and a measure of model-based uncertainty. Neither is a substitute for more drilling or careful geological interpretation.",
        "In a real resource estimate we would define geological domains, fit directional variograms, composite assays, choose search neighborhoods, consider block support and validate results. A real block estimate averages the modeled support of the block, unlike our centre point example.",
        "The essential idea is simple. Use the values we have, and use the information in the spaces between them. That is ordinary kriging."
    ]
}

SCENE_ORDER = list(NARRATION)
