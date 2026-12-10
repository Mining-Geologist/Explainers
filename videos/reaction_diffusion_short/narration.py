FORMAT="short"
MAX_DURATION=180
NARRATION={
    "S1_Pattern": [
        "This maze wasn't drawn. It grew, one calculation at a time. Every pixel follows the same two equations. So where does all that structure come from?",
        "Start with chemical A filling a two-dimensional grid. Add a few small patches of chemical B. These are concentrations, not individual particles. The blue regions have very little B, and gold marks a higher concentration.",
        "First, switch off the chemistry. Diffusion moves concentration from high regions toward low regions. The patches broaden and eventually fade into an almost uniform field."
    ],
    "S2_Rules": [
        "Now restore the reaction. One A and two B react to produce three B. Its rate is proportional to A times B squared. A is consumed, and B helps produce more B.",
        "The Gray Scott model combines this reaction with diffusion. Each grid cell exchanges concentration with its neighbors. Here A diffuses twice as fast as B. A feed term replenishes A, while B is removed at a rate controlled by feed and kill.",
        "To solve these equations on a computer, calculate both changes from the current grid, then update every cell simultaneously. Repeat thousands of times."
    ],
    "S3_Competition": [
        "Run both experiments from exactly the same initial concentrations. Without reactions, diffusion erases the contrast. With reactions, B can maintain concentrated regions while consuming the surrounding A.",
        "Watch the expanding fronts bend and interact. The supply of A and the local production of B compete. Instead of everything becoming uniform, the numerical solution develops a persistent, maze-like pattern."
    ],
    "S4_Parameters": [
        "Change just the feed and kill rates, and the same equations can produce very different structures. These three simulations all start from the same seeds, with the same diffusion rates.",
        "Reaction diffusion is one mathematical mechanism for pattern formation, and related models help us investigate biological development. These are simulated chemical patterns, not a literal model of animal skin.",
        "Nothing in the equations says draw a stripe. The shape emerges from local interactions. That is the power of reaction diffusion."
    ]
}
SCENE_ORDER=list(NARRATION)
