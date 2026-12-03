FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_OneTree": [
        "Suppose a machine has to classify a new sample using two measurements. A single decision tree splits the training data using simple questions. But the answer can depend heavily on the examples it happened to see.",
        "Here are eight training examples. Blue and gold represent two classes. Our white point is a new sample. Imagine training on a slightly different collection of examples.",
        "A random forest asks many trees to make their own predictions, rather than trusting one tree alone."
    ],
    "S2_Grow": [
        "For each tree, sample the training data with replacement. That means some examples appear twice, while others are missing. Also restrict the features available for each split, so different trees can learn different rules.",
        "In our tiny forest, three decision stumps learn from three different resamples. The first and third use the horizontal feature. The second uses the vertical one.",
        "The lines are the actual best splits on those resamples. Notice the new white point lands on different sides depending on the tree."
    ],
    "S3_Vote": [
        "Now ask each tree for a class prediction. The first votes gold, the second votes blue, and the third votes gold. Two out of three favor gold.",
        "For this example we use hard majority voting. Some implementations average class probabilities instead; pure leaves make the two equivalent here. Regression forests average numerical predictions.",
        "Real forests grow many deeper trees. Randomization makes their errors less correlated, and averaging can reduce variance. It does not guarantee correctness. The key difference from boosting is that these trees are trained independently, not sequentially on the previous model's mistakes."
    ]
}
SCENE_ORDER = list(NARRATION)
