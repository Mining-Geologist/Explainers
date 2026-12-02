FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_MixedWaves": [
        "What if I told you this messy-looking signal is really just two simple waves hiding inside each other? Could you pull them apart without knowing the answer?",
        "Here is one wave that completes two cycles per second. Add a smaller wave that completes five cycles. At each moment, add their heights. The mixture looks much harder to read.",
        "The Fourier transform is a way to discover which frequencies are present, and how strongly they contribute."
    ],
    "S2_TestFrequency": [
        "Imagine testing the signal against a rotating arrow. At two turns per second, every sample of our wave becomes an arrow whose length and sign come from the signal.",
        "Add all those arrows together. If the signal contains that frequency, the arrows have a preferred direction and their average does not vanish. Watch the yellow resultant grow.",
        "Try three turns per second instead. This time the arrows mostly cancel. We have found a way to measure whether a particular frequency is in the signal."
    ],
    "S3_Spectrum": [
        "Repeat the test at many frequencies. At two and five, the strength jumps. Everywhere else on this integer-frequency grid, it is essentially zero.",
        "The taller spike belongs to our stronger wave. The spectrum tells us the ingredients of the original signal. Add those ingredients back together and we reconstruct the original shape.",
        "This is a one-second ideal example, with frequencies chosen to align with the test grid. Real recordings can spread energy across nearby frequencies. Phase also matters for reconstruction.",
        "From music and medical imaging to scientific measurements, this is why Fourier analysis is so powerful. It lets us see the frequencies hiding inside a signal."
    ]
}
SCENE_ORDER = list(NARRATION)
