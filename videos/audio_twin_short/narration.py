FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Match": [
        "Spotify Wrapped just introduced Audio Twin: a listener in another country with a similar, distinctive music taste. How could a computer compare millions of musical tastes?",
        "Imagine three listeners. Instead of remembering every song, we describe their listening with a few numbers. Blue represents electronic music, and gold represents rock. These are invented listening profiles, not Spotify data.",
        "One listener has twice as many plays as us, but the same proportions. Another has a very different taste. Which should be our match?"
    ],
    "S2_Direction": [
        "Plot the two numbers as coordinates. Each listener becomes an arrow pointing from zero to their listening profile. Our arrow is blue, the listener with twice our plays is teal, and the different listener is gold.",
        "The teal arrow is longer, but points in exactly the same direction. The gold arrow points somewhere else. Instead of comparing total plays, compare the angle between the arrows.",
        "The cosine of that angle gives a similarity score. One means the same direction. Zero means perpendicular directions. In this example the teal listener scores one, while the gold listener scores about zero point five nine."
    ],
    "S3_Distinctive": [
        "But popular music alone might match almost everybody. What makes a match interesting is sharing something distinctive. Spotify says Audio Twin uses an artist central to your regular listening and another that stands apart from it.",
        "Think of thousands of listeners sharing popular artists, then highlight the much smaller group that shares your unusual favorite as well. This is an illustration of why distinctive tastes can be useful, not a reconstruction of Spotify's algorithm.",
        "The real formula has not been disclosed in full. Our cosine example explains a general recommendation technique. Audio Twin shows how mathematical representations can turn millions of listening histories into meaningful connections."
    ]
}
SCENE_ORDER = list(NARRATION)
