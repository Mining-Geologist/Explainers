# How 3Blue1Brown teaches — principles for our script writer

This is the "taste" document. Every script we write is checked against it.
The visuals are the part people notice, but what really makes these videos
stand out is the **structure of the argument**: the viewer feels like they
discovered the idea themselves.

---

## 1. Start with a question, not a definition

Never open with "Muon is an optimizer that…". Open with a puzzle or a tension
the viewer can feel:

> "Every optimizer is secretly answering one question: *given the gradient, which way should I actually step?*"

The definition arrives only after the viewer *wants* it.

**Test:** could the first 30 seconds be understood by someone who's never heard the term?

## 2. Let the viewer (almost) invent it

The best videos are a guided rediscovery. The structure is:

1. Here is the naive thing anyone would try.
2. Here is the concrete, visible way it goes wrong.
3. What would you *want* to happen instead? (pause)
4. That wish, made precise, *is* the idea.

If the viewer could have guessed the next step half a second before it's
shown, we did it right. Surprise should come from *consequences*, not from
unexplained moves.

## 3. Concrete before abstract, always

- A specific 2×2 matrix before "an m×n matrix".
- Actual numbers (3, 0.1) before σ₁, σ₂.
- One example traced fully before the general rule.

Generalisation is a *payoff*, delivered after the special case is understood:
"Nothing about this used the fact that it was 2×2."

## 4. Notation comes last, and is colour-coded

- Introduce a symbol only after its meaning is on screen.
- Every quantity gets **one colour for the whole video** (e.g. gradient = red,
  update = yellow, singular values = teal). The viewer reads colour before
  they read symbols.
- Equations appear *next to the picture they describe*, and parts of the
  equation light up as the matching part of the picture moves.

## 5. One idea at a time, and complexity accumulates on screen

The visual is a **growing construction**, not a slideshow:

- Start with a single object (a grid, a circle, a ball on a curve).
- Each new idea *adds* to or *transforms* what is already there.
- Prefer `Transform` over clearing the screen. The viewer should see where
  each new thing came from.
- Clear the stage only at genuine chapter boundaries.

Rule of thumb: if a scene introduces two new ideas, split it.

## 6. Anticipate the viewer's objection, out loud

"Now, you might reasonably ask: isn't throwing away the magnitudes throwing
away information?" Voicing the doubt, then resolving it, builds trust and keeps
attention. Each video should have 1–3 of these moments.

## 7. Pause and ponder

Before a key reveal, pose the question and hold the visual for a beat. In the
narration: "Take a moment to think about what you'd want here." In the timing:
a 1.5–2s wait with nothing moving.

## 8. Honest about what's swept under the rug

Say it when we simplify: "The real algorithm doesn't land exactly on 1 —
more on that in a moment." Credibility comes from precision about the limits.

## 9. The narrative arc

| Beat | Purpose | Typical length |
|---|---|---|
| Hook | A question or surprising fact that creates tension | 20–40s |
| Setup | Minimal background the viewer needs, nothing more | 30–60s |
| Naive approach | What anyone would try first | 30–60s |
| The problem | Make the failure *visible* | 30–60s |
| Key insight | The "wish made precise" | 45–90s |
| Mechanics | How it's actually done (cleverness lives here) | 60–120s |
| Payoff | Return to the opening question; results | 30–60s |
| Zoom out | What else this connects to; the deeper principle | 15–30s |

## 10. Voice

- First-person plural: "we", "let's". Curious, not lecturing.
- Short sentences. Spoken rhythm, not written prose.
- Favour vivid verbs over jargon: the matrix *squishes*, *stretches*, *rotates*.
- No hype words ("revolutionary", "game-changing"). Let the idea impress.
- Every sentence should be pointing at something visible on screen.

---

## Checklist for every script

- [ ] Opens with a question, not a definition
- [ ] Naive approach shown *before* the clever one
- [ ] The problem is made visible, not just asserted
- [ ] Each scene introduces exactly one new idea
- [ ] Visual state carries over between scenes inside a chapter
- [ ] Each symbol is introduced after its meaning and keeps one colour
- [ ] At least one voiced objection and one pause-and-ponder
- [ ] Simplifications are flagged
- [ ] Ending returns to the opening question
