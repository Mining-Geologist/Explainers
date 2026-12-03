# 100 prisoners and the hidden loops

Original animated explanation. Source: https://mathworld.wolfram.com/100PrisonersProblem.html. Uniformly random permutation; independent random choices baseline. Exact rational probability and exhaustive 8-box verification included in scenes.py. Illustrative loops not sampled from a real 100-box shuffle. Colors distinguish unknowns, successful loops, and failure.

## S1_Rules

A hundred prisoners face an impossible-looking challenge. Each must find their own number hidden inside one of a hundred randomly shuffled boxes. They can open only fifty boxes each.

They can plan together beforehand, but once the challenge begins, they cannot communicate. Everyone goes free only if every single prisoner succeeds.

If each person chooses fifty boxes independently at random, the chance of everyone winning is one half multiplied by itself a hundred times. Almost zero. Can you think of a better strategy?

## S2_Follow

Here is the trick. Prisoner seven starts with box seven. Inside is number forty-two. So they open box forty-two next.

Inside that box is nineteen. Follow that number to box nineteen. And there it is: seven. Success in just three openings!

Everyone uses this same rule. Start with your own box, then follow the number you discover. The shuffled numbers secretly form closed loops.

## S3_Loops

Imagine a smaller version with eight boxes, and four openings allowed. Here are three loops, of lengths three, three and two. Everyone finds their own number within four openings.

But change the shuffle so five boxes form a single loop. Everyone in that loop needs five openings. Now the whole team loses.

Back to a hundred prisoners. Every person still has a fifty percent chance individually. But their outcomes are linked. Everyone succeeds precisely when the longest loop contains at most fifty boxes.

## S4_Odds

In a random shuffle, the probability of a loop of length k, when k is greater than fifty, is one over k. Two such long loops cannot fit inside a hundred boxes.

Subtract all these failure probabilities from one. The team's chance of success is an astonishing thirty-one point one eight percent. Not guaranteed, but far better than random guessing.

The real trick is not improving anyone's individual odds. It's making their successes happen together. Would you have thought of following the loops?

Five-second uninterrupted timer after the setup. 100 numbered lockers; three animated opening doors with distinct outer labels and interior slips; 8-box loop example; probability reveal. Target 100–140 seconds; render determines duration.
