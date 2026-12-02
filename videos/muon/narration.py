"""Narration for the Muon video — the single source of truth.

Each scene is a list of beats. Each beat is one spoken chunk; the scene code
plays the animations for that beat while it is being spoken.
See script.md for the visual plan that goes with each beat.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "Training a neural network comes down to one move, repeated millions of times. "
        "Look at the gradient, and nudge the weights a little bit downhill.",
        "Every optimizer you've heard of, plain gradient descent, momentum, Adam, "
        "is really an answer to one question. Given the gradient, what step should we actually take?",
        "In late 2024, a new answer called Muon started breaking training speed records. "
        "And the idea behind it is surprisingly geometric.",
        "It starts by taking seriously something we usually ignore. "
        "A weight matrix is not just a bag of numbers.",
    ],
    # ── 2. A matrix is a transformation ─────────────────────────────────
    "S2_MatrixIsTransform": [
        "Here's a small weight matrix. Most optimizers treat it as four separate numbers. "
        "Adam, for instance, gives every single entry its own personal step size.",
        "But a matrix is really a transformation. Feed it a vector, and you get a vector out.",
        "Apply it to every point of the plane at once, and you can watch the whole grid "
        "get stretched, rotated and sheared.",
    ],
    # ── 3. The update is lopsided ───────────────────────────────────────
    "S3_LopsidedUpdate": [
        "Now here's the thing. When we update the weights, the update is a matrix too. "
        "So it's also a transformation.",
        "To see what it does, take every input direction at once, the unit circle, "
        "and push it through the update.",
        "What comes out is a very lopsided ellipse. Along one direction, the push is enormous. "
        "Along the other, almost nothing.",
        "This isn't a quirk of our example. For transformers, the updates from momentum and from Adam "
        "are typically almost low rank. A few directions dominate, and the rest barely move.",
    ],
    # ── 4. SVD ──────────────────────────────────────────────────────────
    "S4_SVD": [
        "To talk about this precisely, there's a beautiful fact. Any matrix, no matter how messy, "
        "does just three things.",
        "It rotates.",
        "It stretches along perpendicular axes.",
        "And then it rotates again.",
        "That's the singular value decomposition. U, times S, times V transpose.",
        "The stretch amounts in the middle are the singular values. For our update, "
        "one of them is huge, and the other is tiny.",
    ],
    # ── 5. Key insight ──────────────────────────────────────────────────
    "S5_Orthogonalize": [
        "So what would we want instead? Take a moment to think about it.",
        "The directions in the update are useful. They tell us which way to move. "
        "The problem is the stretch, which lets one direction drown out all the others.",
        "So here's Muon's move. Keep the rotations. Throw away the stretch. "
        "Replace every singular value with one.",
        "What's left, U times V transpose, is an orthogonal matrix. The ellipse becomes a circle again, "
        "and every direction gets the same size push.",
    ],
    # ── 6. Objection: why is this principled? ──────────────────────────
    "S6_WhyPrincipled": [
        "Now, you might reasonably ask: isn't throwing away the magnitudes throwing away information?",
        "It is. But there's a principled reason to do it. Ask: what is the best step we can take, "
        "if no input direction is allowed to change by more than some fixed amount?",
        "That cap is the spectral norm of the update. And the best step under that cap "
        "turns out to be exactly this matrix. U times V transpose.",
        "So orthogonalizing isn't a hack. It's steepest descent, measured in the geometry "
        "that matrices actually live in. And those small directions are often rare features "
        "the network still needs to learn. Muon turns their volume up.",
    ],
    # ── 7. Newton–Schulz ────────────────────────────────────────────────
    "S7_NewtonSchulz": [
        "There's one practical problem. Computing a full singular value decomposition, "
        "for every weight matrix, at every step, is far too slow.",
        "So Muon uses a trick. Multiply the matrix with itself in this particular pattern, "
        "and the rotations pass straight through. Only the singular values feel it. "
        "Each one simply gets plugged into a polynomial.",
        "So all we need is a polynomial that, applied a few times, drags every number "
        "between zero and one up towards one. Here it is.",
        "Watch what it does to a spread of singular values. One step.",
        "Two.",
        "Five steps, and they've all landed in a band near one.",
        "Not exactly one, somewhere between about point seven and one point three. "
        "But that turns out to be good enough. And it's nothing but matrix multiplications, "
        "which is exactly what GPUs are best at.",
    ],
    # ── 8. Algorithm ────────────────────────────────────────────────────
    "S8_Algorithm": [
        "Put it all together, and Muon is three lines.",
        "Accumulate momentum, just like before.",
        "Orthogonalize it with five Newton Schulz steps.",
        "And take the step.",
        "Muon handles the two dimensional weight matrices in the hidden layers. "
        "The embeddings, the output layer, and the scalar parameters still use AdamW.",
    ],
    # ── 9. Payoff ───────────────────────────────────────────────────────
    "S9_Payoff": [
        "So, does it work? When Muon replaced AdamW in the NanoGPT speedrun, "
        "training got about thirty five percent faster.",
        "And when Moonshot AI scaled it up to large language models, they found it was "
        "roughly twice as compute efficient as AdamW.",
        "So, back to our question. Given the gradient, what step should we take?",
        "Muon's answer: trust the gradient's directions, but not its loudness. "
        "Give every direction an equal say.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
