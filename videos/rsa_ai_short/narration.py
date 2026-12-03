FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Rumor": [
        "Last weekend, a rumor spread that artificial intelligence had broken RSA, one of the mathematical systems used to secure the internet. But did it really happen?",
        "To understand the actual breakthrough, we need to look at a simple puzzle. What happens when you multiply two prime numbers together?"
    ],
    "S2_PrimePuzzle": [
        "A prime number has no positive divisors except one and itself. Take seven and eleven. Multiply them, and we get seventy-seven. We can arrange seventy-seven tiles into seven rows of eleven.",
        "Now hide the two numbers. You only see seventy-seven. Which two primes created it? For a small number, this is easy. But with hundreds of digits, finding the factors becomes a fundamentally difficult computational problem.",
        "RSA uses that asymmetry. The public key contains a large product of primes. The secret key depends on information about those primes. Multiplication is easy; recovering the factors of a properly generated large key is hard."
    ],
    "S3_AICompute": [
        "In September, researcher Stephen Weis reported factoring a public challenge number called RSA eight ninety-six with Claude's assistance. That is a number with two hundred and seventy digits.",
        "Claude helped adapt existing factoring software to graphics processors and coordinate the computation. Imagine dividing a huge task into many pieces and distributing those pieces across a fleet of machines.",
        "At its peak, the project used two thousand and forty-eight graphics processors. Over ten days, the total work was equivalent to roughly thirty years on one graphics processor. It was impressive engineering, not a fundamentally faster factoring algorithm."
    ],
    "S4_Scale": [
        "Now compare the result with RSA twenty forty-eight. Each little square here represents sixty-four bits. The September challenge has fourteen squares, while a modern twenty forty-eight bit modulus has thirty-two.",
        "That does not mean it is only twice as hard. Factoring difficulty grows nonlinearly with size. The researcher explicitly said his result did not break deployed twenty forty-eight bit keys."
    ],
    "S5_ActualNews": [
        "Then came the November announcement. This time Anthropic published theoretical results about a different family of mathematical problems, called lattices. Imagine a repeating grid of points, but in hundreds of dimensions instead of two.",
        "One result improves a theoretical quantum algorithm at very large problem sizes. At practical sizes, it is still slower than existing methods. Independent experts say it does not break the deployed post-quantum standards.",
        "So as of December second, there is no verified break of RSA twenty forty-eight. The real story is that AI is becoming a powerful tool for cryptographic research. That is important enough without the rumor."
    ]
}
SCENE_ORDER = list(NARRATION)
