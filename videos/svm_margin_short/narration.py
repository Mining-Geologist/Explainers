FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
  "S1_Boundary": [
    "Imagine these blue and yellow dots represent two different classes. A new dot arrives, and we need to predict which class it belongs to.",
    "Many straight lines can separate these training points perfectly. But some pass dangerously close to a point. A tiny measurement error could change the prediction.",
    "Instead of choosing just any separating line, a support vector machine looks for the one with the widest possible margin."
  ],
  "S2_Margin": [
    "These dashed lines touch the closest training points on either side of our boundary. The space between them is the margin.",
    "Watch the boundary rotate. At each angle, we place it halfway between the closest opposing projections. The margin grows until we reach the maximum.",
    "The points touching the margin are called support vectors. In this perfectly separable example, they determine the optimal boundary. Points farther away do not need to touch it."
  ],
  "S3_Kernel": [
    "But what happens when one class surrounds the other? No straight line can separate these two rings in their original plane.",
    "Give each point a new feature: its squared distance from the origin. The inner points receive small values and the outer points receive large values.",
    "In this new feature space, a flat boundary separates the classes. Seen back in the original plane, that boundary becomes a circle."
  ],
  "S4_Result": [
    "A kernel lets an SVM compute similarities corresponding to a transformed feature space without explicitly constructing every new coordinate.",
    "Real data can overlap, so soft margin SVMs allow some violations in exchange for a wider margin. The regularization parameter controls that tradeoff.",
    "The central idea is simple: find a boundary with room to spare, and use a suitable feature space when a straight line is not enough."
  ]
}
SCENE_ORDER = list(NARRATION)
