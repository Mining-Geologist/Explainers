FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Guess": [
        "How can a collection of simple, inaccurate models make a surprisingly good prediction? Watch these eight training examples. Our goal is to predict the gold dots from their horizontal position.",
        "Start with the simplest possible prediction: the average target, five. That flat blue line is our entire model. The red gaps show how far off each prediction is.",
        "Instead of throwing the model away, train a new model to predict those errors. This is the clever idea behind gradient boosting."
    ],
    "S2_Repair": [
        "Here are the residuals: actual value minus prediction. A tiny decision tree can split them into two groups, and predict the average residual in each group.",
        "The best split in this example gives minus three on the left and plus three on the right. Add half of those corrections to the original prediction. The left side moves down and the right side moves up.",
        "Why only half? A learning rate controls how much we trust each new correction. We make a smaller improvement rather than immediately applying the full correction."
    ],
    "S3_Repeat": [
        "Now calculate the residuals again. Fit another tree to the new errors, and add another correction. Every tree is trained on what the current ensemble still gets wrong.",
        "Watch the first six rounds. The prediction becomes a more detailed staircase, and the training error falls. These curves come from actual regression stumps fitted to the eight samples.",
        "For squared error, residuals are the negative gradient of the loss. Other losses use their own negative gradients. Boosting is powerful, but too many trees can overfit, so we validate on unseen data. Build a model, correct its mistakes, repeat."
    ]
}
SCENE_ORDER = list(NARRATION)
