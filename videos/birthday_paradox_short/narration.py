FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Room": [
        "Imagine walking into a room with twenty-three strangers. Would you bet that any two of them share a birthday? Most people think the chance is tiny. There are three hundred and sixty-five possible birthdays.",
        "But we are not asking whether someone matches your birthday. Every person can match every other person. Watch what happens when we draw the connections.",
        "Twenty-three people make two hundred and fifty-three different pairs. More opportunities for a match than you probably imagined."
    ],
    "S2_Count": [
        "Instead of counting matches directly, imagine nobody matches. The first person can have any birthday. The second must avoid one day. The third must avoid two.",
        "Keep going. Each new person has fewer available days if everyone before them has a different birthday. Multiply those fractions to get the chance of no match.",
        "For twenty-three people, the probability of no shared birthday is about forty-nine percent. Subtract it from one, and the probability of at least one match is just over fifty percent."
    ],
    "S3_Reveal": [
        "Watch the curve as we add people. At ten people the chance is only about twelve percent. At twenty-three it passes fifty percent. At fifty people it is about ninety-seven percent.",
        "This assumes independent birthdays, equally likely across three hundred and sixty-five days, ignoring leap day. Real birthdays are not perfectly uniform. But the surprising pattern remains.",
        "The secret is not the number of people. It is the rapidly growing number of possible pairs. That is the birthday paradox."
    ]
}
SCENE_ORDER = list(NARRATION)
