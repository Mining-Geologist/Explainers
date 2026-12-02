# Narration beats, synchronized with scenes.py.
NARRATION = {
    "S1_Question": [
        "Imagine you are evaluating a gold deposit. You have three assays along a transect. One gram per tonne here, two just beside it, and eight farther away. Between them is a location you have never sampled.",
        "Before committing to another drillhole, you want an estimate at that location. But three measurements are not three independent votes. Two of them are almost neighbours, and they may be telling us much the same thing.",
        "How do we use both the values and the geometry to make a defensible prediction? Ordinary kriging gives us a precise way to answer that question. We will build the idea from these three samples."
    ],
    "S2_Distance": [
        "The most obvious answer is to take the average. One plus two plus eight, divided by three, gives three point six seven. But this answer would be identical no matter where our target was.",
        "A more spatial answer gives nearby samples more influence. Inverse distance squared weights depend on how far each sample is from our target. Here that gives an estimate of three point three two grams per tonne.",
        "Now look at the two blue samples on the left. Their distances to the target are not the whole story. They are also close to each other. If the geology is spatially continuous, their information overlaps. A distance-only rule cannot explicitly account for that.",
        "Wouldn't it be useful to measure how much information we expect two samples to share, not just how far each is from our target?"
    ],
    "S3_Continuity": [
        "Start with two locations in the same geological domain. When their separation is small, their grades may tend to be similar. As we move them apart, that similarity often weakens.",
        "The experimental semivariogram measures half the average squared difference between pairs of observations, grouped by separation and, where appropriate, direction. We fit a valid spatial model to these observations.",
        "For this tiny illustration we choose a model rather than pretending three samples are enough to fit one. The exponential model shown here has a sill of one and a scale of four metres. It has no nugget. The sill is approached gradually, not reached exactly at four metres.",
        "The covariance is the complementary quantity in this stationary model. As semivariance increases, covariance decreases. Now we can translate any distance into a measure of shared spatial variation."
    ],
    "S4_Redundancy": [
        "Return to our three measurements. Samples A and B are one metre apart. Samples A and C are eight metres apart. Put those distances through our covariance model and compare the results.",
        "The close pair has a covariance of about zero point seven eight. The distant pair has a covariance of only zero point one four. The stronger connection represents information that is more redundant under this model.",
        "We can calculate this for every pair of observations, including each sample with itself. The result is a covariance matrix. It describes the entire configuration of our samples, not just their relationship to the target.",
        "We also calculate a separate vector of covariances between the samples and the target. The two pieces together are the ingredients ordinary kriging needs."
    ],
    "S5_Weights": [
        "Suppose our prediction is a weighted sum of the three assays. We do not know the mean grade, but ordinary kriging assumes that the mean is constant in the domain being modeled, or locally within the chosen neighborhood.",
        "Imagine every assay is increased by one gram per tonne. A sensible predictor should increase by one as well. That is why the weights must add up to exactly one. This preserves an unknown constant mean in expectation.",
        "There are infinitely many sets of weights that satisfy that condition. Ordinary kriging chooses the set that minimizes the model-based variance of prediction error, among linear unbiased estimators.",
        "Add a row and column of ones to the covariance matrix. The additional unknown is a Lagrange multiplier, which enforces the constraint. We solve this system of four simultaneous equations to get the three weights.",
        "Notice the result. A gets about nine percent, B gets forty nine percent and C gets forty three percent before rounding. The isolated sample now has much more influence than under inverse distance weighting. The exact weights add to one."
    ],
    "S6_Estimate": [
        "Now the hard part is done. Multiply each observed grade by its calculated weight. Add the three contributions. The prediction is about four point four eight grams per tonne.",
        "Compare that with the inverse distance estimate. We are not claiming that the higher value is necessarily closer to the unknown truth. Rather, ordinary kriging uses both the target distances and the redundancy among observations, under our chosen covariance model.",
        "Move the target along the transect and solve the same system repeatedly. The predicted grade traces this curve. With our zero nugget model and exact observations, the curve passes through each measured value. Different assumptions or data treatment can change that behavior."
    ],
    "S7_Uncertainty": [
        "One of the most useful outputs is not a grade at all. It is a measure of uncertainty. For this covariance convention, the kriging variance is the variance at the target, minus the weighted covariance with the samples, minus the multiplier.",
        "At our target that variance is about zero point seven four, in squared grade units. Its square root is the model-based standard deviation of the prediction error, about zero point eight six grams per tonne.",
        "Calculate the variance for each position along the transect. It is zero at the measured locations in this exact, zero nugget example, and grows in the gap between samples.",
        "Notice that this curve depends on the sample locations and the chosen covariance model, not directly on the three grade values once that model is fixed. It is not a measured error, a guarantee, or a full accounting of geological uncertainty."
    ],
    "S8_Payoff": [
        "In a real resource estimate we would do much more. Define geological domains, examine directional variograms and anisotropy, choose sample support and a search neighborhood, and validate the estimates. Block kriging also accounts for the support of the block.",
        "But the core idea is the same. Ordinary kriging combines a spatial continuity model with the sample geometry to assign weights. Those weights preserve an unknown constant mean and minimize the model-based error variance.",
        "Return to the question we started with. How do we estimate the grade where we have no sample? We use the information in the measurements, and the information in the spaces between them. That is ordinary kriging."
    ]
}

SCENE_ORDER = list(NARRATION)
