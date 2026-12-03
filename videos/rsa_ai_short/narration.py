FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Rumor": [
        "Last weekend, a rumor spread that AI had broken RSA, a mathematical system used to secure the internet. Did it really happen?",
        "To understand what actually happened, start with a simple multiplication puzzle."
    ],
    "S2_PrimePuzzle": [
        "A prime number has only two positive divisors: one and itself. Multiply seven by eleven. We get seventy-seven tiles, in seven rows of eleven.",
        "Hide the two numbers. Which primes produced seventy-seven? Easy here, but finding factors of a number hundreds of digits long can be extremely difficult.",
        "RSA exploits that asymmetry. The public key contains a large product of primes. The secret key depends on those primes. Multiplication is easy; recovering the factors is hard."
    ],
    "S3_AICompute": [
        "On September nineteenth, Stephen Weis factored a public challenge called RSA eight ninety-six with Claude's help. That's a two hundred and seventy digit number.",
        "Claude adapted existing factoring software to graphics processors and coordinated the computation, distributing work across a fleet of machines.",
        "At peak, two thousand and forty-eight graphics processors worked on the project. Over ten days, they used roughly thirty GPU-years of computation. Impressive engineering, not a fundamentally faster factoring algorithm."
    ],
    "S4_Scale": [
        "Compare this with RSA twenty forty-eight. Each square represents sixty-four bits. Fourteen squares for the September challenge, thirty-two for a modern key.",
        "Factoring difficulty grows nonlinearly with size. The researcher explicitly said this result does not break deployed twenty forty-eight bit keys."
    ],
    "S5_ActualNews": [
        "November's announcement was about different mathematics: lattices. Imagine a repeating grid of points, but in many dimensions rather than two.",
        "Anthropic found a theoretical quantum algorithm that improves on existing methods at extremely large problem sizes. It is still slower at practical sizes. The deployed post-quantum standards are not broken by this result.",
        "As of December second, there is no verified RSA twenty forty-eight break. The real story is that AI is becoming a powerful cryptographic research tool. That matters without the rumor."
    ]
}
SCENE_ORDER = list(NARRATION)
