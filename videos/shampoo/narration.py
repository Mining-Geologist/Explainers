"""Narration for the Shampoo video: the single source of truth.

Each scene is a list of beats; each beat is one spoken chunk.
See script.md for the visual plan and sources.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "Every optimizer is an answer to one question. Given the gradient, what step should we take?",
        "The obvious answer is: step downhill. The gradient tells you which way is steepest, so go that way.",
        "But here's the catch. Downhill is often not the way to the bottom. "
        "And an optimizer called Shampoo is built around taking that problem seriously.",
    ],
    # ── 2. The ravine ───────────────────────────────────────────────────
    "S2_Ravine": [
        "Picture the loss as a long, narrow valley. Each ring here is a contour, "
        "a set of weights that all have the same loss. The bottom is at the center.",
        "The gradient always points straight across the contour lines. "
        "In a narrow valley, that means it points almost directly into the valley wall, "
        "not along the floor towards the bottom.",
        "So gradient descent zig zags. It bounces from wall to wall, "
        "and only creeps along the floor, which is where the real progress is.",
    ],
    # ── 3. Preconditioning ─────────────────────────────────────────────
    "S3_Precondition": [
        "There's an old fix for this, called preconditioning. Before stepping, reshape space, "
        "so that the narrow valley becomes a perfectly round bowl.",
        "In a round bowl, downhill really does point at the bottom. One step, straight to the center.",
        "Then map back to the original space. The same step is now a straight line down the valley, no zig zag.",
        "In practice, reshaping space just means multiplying the gradient by a matrix, the preconditioner, "
        "built from how curved the loss is in each direction.",
    ],
    # ── 4. Adam is diagonal ─────────────────────────────────────────────
    "S4_AdamDiagonal": [
        "Adam does a version of this. It keeps a separate scale for every coordinate, "
        "which means it can only stretch space along the axes.",
        "That would be enough if the valley lined up with the axes. But ours is tilted. "
        "Stretching each coordinate on its own helps a little, but we still zig zag.",
        "To straighten out a tilted valley, the preconditioner has to mix coordinates together. "
        "It has to be a full matrix.",
    ],
    # ── 5. Too big ──────────────────────────────────────────────────────
    "S5_TooBig": [
        "And that's where it gets expensive. A full preconditioner has one entry "
        "for every pair of parameters.",
        "Take a single layer with a thousand by thousand weight matrix. That's a million parameters.",
        "Its full preconditioner would be a million by a million. A trillion numbers, for one layer. "
        "There is no way to store that, let alone invert it.",
    ],
    # ── 6. Shampoo's idea ───────────────────────────────────────────────
    "S6_TwoSmall": [
        "Shampoo's key move is to remember something we usually forget. "
        "These parameters aren't a long list. They form a matrix, with rows and columns.",
        "So instead of one giant preconditioner, keep two small ones. "
        "L, for the rows, built by adding up G times G transpose at every step.",
        "And R, for the columns, built by adding up G transpose times G.",
        "For our thousand by thousand layer, that's two matrices of a million entries each. "
        "Two million numbers, instead of a trillion.",
        "And the two together, combined with what's called a Kronecker product, "
        "stand in for the giant preconditioner. Every block of the big matrix is just R, scaled by one entry of L.",
    ],
    # ── 7. The update ───────────────────────────────────────────────────
    "S7_Update": [
        "Then the update reshapes the gradient from both sides. "
        "L to the minus one quarter on the left, R to the minus one quarter on the right.",
        "Why a quarter? The ideal full matrix method takes the inverse square root of one giant matrix. "
        "Shampoo's paper shows that the square roots of L and R, glued together, stand in for that giant matrix. "
        "An inverse square root of a square root is a fourth root, one on each side. "
        "Later work suggests a half on each side can work even better, so the exact power is still debated.",
        "L rebalances the rows of the gradient, and R rebalances its columns. "
        "Directions that have been loud get turned down, and quiet ones get turned up.",
    ],
    # ── 8. The twist: Muon ──────────────────────────────────────────────
    "S8_MuonInside": [
        "Now here's something lovely, pointed out by Jeremy Bernstein and Laker Newhouse. "
        "Suppose Shampoo had no memory at all, and built L and R from the current gradient alone.",
        "Write the gradient as U S V transpose. Then G G transpose is U S squared U transpose, "
        "and its minus one quarter power is U, S to the minus one half, U transpose. "
        "The right side works the same way.",
        "Multiply everything out, and the S's cancel completely. What's left is U V transpose.",
        "That's exactly the update of Muon, the optimizer behind a string of recent training speed records. "
        "Muon is Shampoo with the memory switched off.",
        "Shampoo keeps a running history, so it knows which directions have been loud over time, "
        "not just in this one step.",
    ],
    # ── 9. In practice ──────────────────────────────────────────────────
    "S9_Practice": [
        "The catch is computing those fourth roots. That needs an eigendecomposition, which is slow.",
        "So practical Shampoo recomputes them only every few hundred steps, off to the side, "
        "and reuses the old ones in between. It also borrows the size of each step from a simpler optimizer, "
        "like AdaGrad or Adam, and keeps only Shampoo's direction. That trick is called grafting.",
        "With those tricks, Shampoo works at scale. Google reported running it in production "
        "to train its search ads model.",
        "And in 2024, a distributed version of Shampoo won the external tuning track "
        "of the AlgoPerf benchmark, training about twenty eight percent faster than the baseline.",
    ],
    # ── 10. Payoff ──────────────────────────────────────────────────────
    "S10_Payoff": [
        "So, back to our question. Given the gradient, what step should we take?",
        "Adam's answer: give every number its own step size.",
        "Shampoo's answer: reshape the whole space, so downhill points to the bottom. "
        "And make that affordable by using the structure the weights already have. Rows, and columns.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
