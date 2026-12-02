"""Narration for the LoRA video — the single source of truth.

Each scene is a list of beats. Each beat is one spoken chunk; the scene code
plays the animations for that beat while it is being spoken.
See script.md for the visual plan and sources.
"""

NARRATION = {
    # ── 1. Hook ─────────────────────────────────────────────────────────
    "S1_Hook": [
        "Suppose you have a giant pre-trained language model, like GPT-3, "
        "with a hundred and seventy five billion parameters. "
        "Just storing its weights takes three hundred and fifty gigabytes.",
        "Now suppose you want to adapt it for a hundred different jobs: "
        "writing SQL, summarizing doctor's notes, reviewing code, reading contracts.",
        "That raises a simple, practical question. "
        "How do you adapt a giant model without copying the whole thing?",
        "In 2021, a paper called LoRA answered that question with a single piece of linear algebra. "
        "And it's so clean you can see the whole idea in one picture.",
    ],
    # ── 2. Naive approaches fail ────────────────────────────────────────
    "S2_NaiveFail": [
        "The obvious first try is full fine-tuning: unlock all the weights and train them on each task. "
        "Now every single task needs its own three hundred and fifty gigabyte checkpoint. "
        "A hundred tasks means thirty five terabytes of storage.",
        "Even worse, training one copy with Adam takes over a terabyte of GPU memory, "
        "just to hold the gradients and optimizer states.",
        "So researchers tried a second idea: freeze the giant model, and insert small trainable adapter layers "
        "between the blocks.",
        "That saves storage. But every token now has to pass through extra layers in sequence, "
        "which slows down every single prediction.",
        "What we really want is both: tiny files to store, and zero extra delay at inference time.",
    ],
    # ── 3. What low rank actually means ─────────────────────────────────
    "S3_WhatIsRank": [
        "To see how to get both, let's zoom in on one geometric idea: matrix rank.",
        "Take every input direction on the unit circle and push it through a matrix. "
        "A rank-one matrix squashes the entire circle flat onto a single line. "
        "No matter what goes in, every output is just a scaled copy of one direction.",
        "In numbers, a four-by-four rank-one matrix looks like sixteen entries, "
        "but it's really built from just one column times one row. "
        "Eight numbers generate the entire grid.",
        "Add a second column-times-row piece, and you get rank two. "
        "In general, a rank r matrix is just a tall thin matrix B times a short wide matrix A.",
    ],
    # ── 4. The LoRA bottleneck ──────────────────────────────────────────
    "S4_Bottleneck": [
        "Now come back to fine-tuning a single layer. We start with a pre-trained weight matrix, W zero. "
        "Full fine-tuning adds a brand new change matrix, delta W, of the exact same size.",
        "For a thousand-by-thousand layer, delta W has one million entries to learn. "
        "Take a moment to think. Does adapting an already-smart model really need "
        "all one million knobs moving independently?",
        "LoRA bets no. Freeze W zero completely. "
        "And instead of learning a full square for delta W, squeeze it through a tiny bottleneck: "
        "B times A, with rank r.",
        "Set r to four. Now B has four thousand numbers, and A has four thousand numbers. "
        "Eight thousand trainable parameters instead of a million, "
        "a hundred and twenty five times smaller for this one layer.",
    ],
    # ── 5. How it trains ────────────────────────────────────────────────
    "S5_HowItTrains": [
        "During training, LoRA runs as a parallel bypass right beside the frozen weights. "
        "An input vector x goes through W zero on the left, and through A, then B, on the right. "
        "Then we simply add the two outputs together.",
        "There's a neat detail at step zero. "
        "A is initialized with small random Gaussian numbers, while B starts at all zeros.",
        "So at the very beginning, B times A is exactly zero. "
        "The model starts off behaving identically to the pre-trained checkpoint, with no random jolt.",
        "And that fraction, alpha over r, rescales the branch. "
        "So if you try a larger or smaller rank, the size of the update stays steady "
        "without retuning the learning rate.",
    ],
    # ── 6. Zero inference latency & adapter swapping ────────────────────
    "S6_ZeroLatency": [
        "Now here's the magic trick that serial adapters couldn't do. "
        "Because the bypass is purely linear, once training is finished, we don't need two branches at all.",
        "Just multiply B times A, scale by alpha over r, and add the result straight into W zero.",
        "The parallel branch vanishes. You are left with one ordinary weight matrix, "
        "the exact same size as before. Inference latency overhead is literally zero.",
        "And if you need to switch tasks in production? "
        "Keep one shared three hundred and fifty gigabyte base model in memory. "
        "Subtract the old B A, add the new thirty five megabyte adapter, and you've swapped skills in milliseconds.",
    ],
    # ── 7. Objection: why does rank 4 even work? ────────────────────────
    "S7_WhyItWorks": [
        "Now, you might reasonably ask: how on earth can a rank-four nudge "
        "match changing all one hundred and seventy five billion weights?",
        "The key is that pre-training already did the heavy lifting. "
        "Think of W zero as holding a huge library of directions: "
        "some loud, general language features, and many quiet, specialized ones.",
        "When the LoRA authors compared delta W to W zero, they found something surprising. "
        "The update barely repeats the loudest directions already in W zero. "
        "Instead, it picks out a handful of quiet, task-specific directions and amplifies them by roughly twenty times.",
        "Fine-tuning isn't rebuilding the model's brain from scratch. "
        "It's finding the few dials that matter for your task, and turning them way up.",
    ],
    # ── 8. In practice and caveats ──────────────────────────────────────
    "S8_InPractice": [
        "In the original paper, the authors applied LoRA only to the attention projections, "
        "especially the query and value matrices, with rank four or eight.",
        "Later practice showed that adding LoRA to the remaining attention matrices and the feed-forward layers "
        "often works even better, while still staying tiny.",
        "And let's be honest about what gets swept under the rug. "
        "If you're teaching a model something totally foreign, like a brand new language, "
        "a tiny rank can run out of capacity.",
        "Also, the zero-latency merge works cleanly when everyone shares one task. "
        "If a single batch mixes requests from different adapters, "
        "you have to keep the small B A branches unmerged, at a modest cost.",
    ],
    # ── 9. Payoff ───────────────────────────────────────────────────────
    "S9_Payoff": [
        "Put it to the test on GPT-3, and the numbers are striking. "
        "Trainable parameters drop by ten thousand times, shrinking checkpoints from three hundred and fifty gigabytes "
        "to thirty five megabytes, while matching or beating full fine-tuning.",
        "Training GPU memory drops by roughly three times, from one point two terabytes down to three hundred and fifty gigabytes. "
        "And inference adds zero extra latency.",
        "So, back to our opening question. "
        "How do you adapt a giant model without copying the whole thing?",
        "LoRA's answer: freeze what it already knows, and only learn the tiny, low-rank nudge.",
    ],
}

SCENE_ORDER = list(NARRATION.keys())
