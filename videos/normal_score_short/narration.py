# Native vertical short. Each spoken chunk corresponds to one animation beat.
FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_TheProblem": [
        "Can you turn this extremely skewed gold-grade distribution into a bell curve without changing which samples rank highest?",
        "These are eighty-one synthetic gold assays. Most are small, but a few are much larger. Subtracting the mean and dividing by the standard deviation would change the scale, not the shape.",
        "Normal-score transformation does something different. It changes the spacing between values, while keeping their order."
    ],
    "S2_RankAndProbability": [
        "Sort the assays from smallest to largest. Now forget the grades for a moment, and look at where each value sits in the ordered list.",
        "Assign each rank a cumulative probability. For equal weights, take the rank minus one half, divided by the number of samples. The midpoint convention keeps us away from zero and one.",
        "Here is the sixty-fifth sample out of eighty-one. Its cumulative probability is about eighty percent. Keep that probability in mind."
    ],
    "S3_QuantileMatch": [
        "On the standard normal cumulative curve, find exactly the same probability. Travel horizontally to the curve, then down to the axis. We arrive at a normal score of about zero point eight three.",
        "That is the whole idea: match quantiles, not values. The middle-ranked sample maps to zero, and the lowest and highest ranks map to negative and positive scores.",
        "Apply the same rule to every sample. The crowded low-grade values spread apart, while the long high-grade tail compresses. Watch the dots rearrange into a nearly Gaussian distribution."
    ],
    "S4_WhyItMatters": [
        "The rank order is unchanged. The transformed histogram is approximately bell-shaped, with mean zero and standard deviation close to one. Finite samples need not give an exact unit variance.",
        "This is useful in Gaussian geostatistical workflows such as sequential Gaussian simulation. But transforming the marginal distribution alone does not guarantee a jointly Gaussian spatial model.",
        "Keep the transformation table so simulated scores can be mapped back into grade units. For real data, handle tied grades, declustering weights and tail extrapolation carefully.",
        "Same ranks. New distribution. That is normal-score transformation."
    ]
}

SCENE_ORDER = list(NARRATION)
