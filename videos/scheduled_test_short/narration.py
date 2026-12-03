FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Square": [
        "Could you cover a square using smaller copies of the same square? Here is one copy, half as wide. It leaves three corners exposed. Can three copies ever be enough?",
        "Each smaller square can contain at most one original corner. So we need at least four. Slide four half-sized squares into place and every point is covered."
    ],
    "S2_Cube": [
        "Now imagine the same puzzle in three dimensions. A cube has eight corners. A smaller cube with the same orientation cannot contain two of those corners, because its side is shorter.",
        "Cut the original cube in half along each of its three axes. Eight little cubes fit exactly. Watch them separate, then come back together. Eight is both necessary and sufficient for a cube."
    ],
    "S3_Convex": [
        "But what if the shape is not a cube? A convex shape has no inward dents: a straight segment joining any two points inside stays inside. A dented shape can fail that test.",
        "For decades mathematicians wondered whether eight smaller copies always suffice for any solid convex shape in three dimensions. The copies may shrink and slide, but cannot rotate. The cube shows that eight would be the best universal guarantee."
    ],
    "S4_Proof": [
        "On November twenty-fourth, researchers posted a proof of exactly that statement. Google says an experimental system using Gemini Four Carbon helped discover the proof, and the authors report formal verification using Lean Four.",
        "Lean is a proof checker. It checks formal logical steps, rather than trusting a plausible sounding explanation. Our cube demonstration is not the general proof, and the result concerns three dimensions, not every dimension.",
        "So the answer to our opening puzzle grows into a much deeper idea. Eight copies are enough for every convex solid in three dimensions, according to the new proof."
    ]
}
SCENE_ORDER = list(NARRATION)
