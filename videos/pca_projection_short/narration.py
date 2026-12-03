FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Question": [
        "Could you delete half the columns in a dataset without losing most of its variation? Imagine two measurements of the same collection of objects, plotted as dots.",
        "If we keep only the horizontal coordinate, we flatten the cloud. Some objects that were distinct now land close together. Keeping only the vertical coordinate has a similar problem.",
        "But look at the diagonal shape. What if we could choose a completely new direction instead of being stuck with the original axes?"
    ],
    "S2_Rotate": [
        "First subtract the average of each measurement, moving the center of the cloud to zero. This changes its position, not its shape.",
        "Now imagine a rotating ruler through the center. Each dot casts a perpendicular shadow onto it. Watch the spread of those shadows change as the ruler turns.",
        "Which direction would you choose? We want the shadows to spread out as much as possible, so the projected coordinates preserve the largest share of the original variance."
    ],
    "S3_Components": [
        "The winning direction is called principal component one. A second direction, perpendicular to it, captures the remaining variation in this two dimensional example.",
        "Rotate our view so the first component becomes horizontal. Every dot still represents the same object, but now its coordinates describe a different pair of measurements.",
        "For this deliberately constructed dataset, the first component captures ninety six percent of the total variance. The second captures just four percent."
    ],
    "S4_Compress": [
        "Now drop the second coordinate. The dots collapse onto a single number line. We have reduced two numbers per object to one, at the cost of four percent of the variance.",
        "Real datasets can have hundreds of features. PCA finds these directions using linear algebra, not by physically spinning a ruler. Features with different units may need scaling first.",
        "And high variance does not always mean useful information. But when the variation is concentrated in a few directions, PCA can make complicated data much easier to explore."
    ]
}
SCENE_ORDER = list(NARRATION)
