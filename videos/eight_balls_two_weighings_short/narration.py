FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Challenge": [
        "Eight balls look exactly alike, but one is heavier. You have a balance scale and only two weighings. Can you find the heavy ball, no matter which one it is?",
        "Think carefully. You have five seconds."
    ],
    "S2_First": [
        "The trick is to weigh three balls against three, and leave two out.",
        "If the scale balances, the heavier ball must be one of the two you left out.",
        "If one side tips down, the heavier ball is among the three on that side. Either way, only two or three candidates remain."
    ],
    "S3_Second": [
        "If two balls remain, weigh one against the other. The lower side wins.",
        "If three remain, compare any two and leave the third aside. If one side tips down, that ball is heavier.",
        "But if they balance, the third ball must be heavier. That works for every possible hidden ball.",
        "Two weighings. Guaranteed. Did you solve it before the timer ran out?"
    ]
}
SCENE_ORDER = list(NARRATION)
