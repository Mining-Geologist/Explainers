FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Puzzle": [
        "How can a computer discover groups in data without being told what the groups are? Look at these points. You can probably see two clusters, but the computer starts with no labels.",
        "Give the algorithm two movable centers, both starting in awkward places. Each center represents a possible cluster. The first thing the algorithm does is ask which center each point is closest to.",
        "Color every point according to its nearest center. This first assignment is imperfect. Some points clearly belong somewhere else, but the centers have not learned yet."
    ],
    "S2_Move": [
        "Now move each center to the average position of the points assigned to it. The average is the center of mass of its group, as if all points had equal weight.",
        "The moved centers change which points are closest to them. Reassign all points, and then move the centers again. Watch how the colored regions reorganize.",
        "These are actual Euclidean distances and means, not a hand drawn result. Each assignment and update decreases or leaves unchanged the sum of squared distances to the assigned centers."
    ],
    "S3_Result": [
        "Repeat until assignments stop changing. Our two centers settle inside the two groups. This algorithm is called k-means. K is the number of groups we ask it to find.",
        "But what if we ask for three clusters, or start the centers somewhere else? K-means can give a different result. It favors compact groups and can get stuck at a local optimum.",
        "So we often try multiple initializations and scale our features appropriately. K-means doesn't know what a real category means. It simply alternates two operations: find the nearest center, then move the center to the mean."
    ]
}
SCENE_ORDER = list(NARRATION)
