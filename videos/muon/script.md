# Muon: trust the direction, not the loudness

**Target:** about 6 minutes. **Audience:** knows what a gradient and a matrix are; hasn't met SVD intuitively.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan*.

## The arc (see docs/teaching_principles.md §9)

| Beat | Scene | One idea |
|---|---|---|
| Hook | S1 | Every optimizer answers: *given the gradient, what step?* |
| Setup | S2 | A matrix is a transformation, not four numbers |
| Problem | S3 | The update squashes the circle into a thin ellipse (almost low rank) |
| Tool | S4 | SVD = rotate → stretch → rotate |
| Insight | S5 | Keep the rotations, drop the stretch: UVᵀ |
| Objection | S6 | "Isn't that throwing away information?" → steepest descent under the spectral norm |
| Mechanics | S7 | Newton–Schulz: a polynomial that pushes singular values toward 1 |
| Recap | S8 | Muon in three lines |
| Payoff | S9 | Results, and the return to the opening question |

## Colour ledger (fixed for the whole video)

| Thing | Colour |
|---|---|
| Weights W | blue |
| Gradient / raw update G | red |
| Orthogonalized update UVᵀ | yellow |
| Singular values σ | teal |
| Rotations U, V | purple / pink |
| Unit circle (inputs) | white |

## Visual plan

### S1 Hook
1. A loss curve with a ball. The ball takes small steps downhill, with a red gradient arrow at each step.
2. The question card appears at the top: **"Given the gradient, what step do we take?"** The labels "SGD", "Momentum" and "Adam" fade in as possible answers.
3. The "Muon" title card appears, with the subtitle "MomentUm Orthogonalized by Newton–Schulz".
4. The ball and curve shrink away. A 2×2 grid of numbers (a weight matrix in blue) takes their place.

### S2 Matrix is a transformation
1. The 2×2 matrix sits at top left. Each entry briefly gets its own little "step size" tag, which is Adam's per-entry view.
2. The tags fade. A coordinate plane appears, with one vector going in and coming out.
3. The whole grid is transformed by the matrix (`ApplyMatrix`). Ghost basis vectors are shown.

### S3 The lopsided update
1. A clean plane appears, with the label "update G" in red. The *same visual language* as S2 carries over.
2. The white unit circle is drawn, along with a few input arrows around it.
3. The circle is transformed by G (σ₁ ≈ 2.6, σ₂ ≈ 0.12) into a thin red ellipse. The long axis gets a "huge" brace and the short axis a "tiny" one.
4. The caption appears: "Real transformer updates: almost low rank".

### S4 SVD
1. The circle is back. It morphs in three stages: rotate by Vᵀ (pink), stretch by S (teal), rotate by U (purple). Each part of the equation **G = U S Vᵀ** lights up as its stage plays.
2. Teal bars appear for σ₁ and σ₂: one tall, one stubby.

### S5 Orthogonalize
1. Pause and ponder: hold the ellipse and the bars. A "?" appears.
2. The bars animate to height 1. **S → I** happens in the equation, and the ellipse turns into a *yellow* circle. A marker dot shows the circle has been rotated, not left alone.
3. The label **O = U Vᵀ** appears with "orthogonal: every direction, same size push".

### S6 Why principled
1. The objection text appears.
2. The constraint is shown: the update may move any unit input by at most η, drawn as a dashed circle of radius η.
3. The math: maximise ⟨G, −ΔW⟩ subject to ‖ΔW‖ ≤ η, giving ΔW = −η·U Vᵀ.
4. "Rare directions" are made visible: the short axis gets a "volume" boost arrow.

### S7 Newton–Schulz
1. The text "SVD every step: too slow ✗".
2. The matrix pattern **X ← aX + b(XXᵀ)X + c(XXᵀ)²X** turns into **σ ← aσ + bσ³ + cσ⁵**, where each singular value goes through the polynomial.
3. Axes with the graph of φ(x) = 3.4445x − 4.7750x³ + 2.0315x⁵, the line y = 1, and a shaded band [0.7, 1.3].
4. Teal dots on a number line (singular values spread over 0.02 to 1) are iterated: step 1, step 2, …, step 5, and they all land in the band.
5. The caption: "only matrix multiplications → fast on GPUs".

### S8 Algorithm
Three lines appear one at a time, colour-coded:
```
B ← μB + G                (momentum)
O ← NewtonSchulz5(B)      (orthogonalize)
W ← W − η·O               (step)
```
Then a small diagram of a network: the hidden layers are tagged "Muon" and the embedding, head and scalar parameters are tagged "AdamW".

### S9 Payoff
1. Stat card: "NanoGPT speedrun: 1.35× faster". Source: Keller Jordan, Dec 2024.
2. Stat card: "~2× compute efficiency vs AdamW". Source: Moonshot AI, *Muon is Scalable*, Feb 2025.
3. The question from S1 comes back.
4. The final image: the red ellipse turns into a yellow circle, with the tagline *"Trust the direction, not the loudness."*

## Facts and sources
- Keller Jordan, "Muon: An optimizer for hidden layers in neural networks", Dec 2024: https://kellerjordan.github.io/posts/muon/
  - Newton–Schulz coefficients (3.4445, −4.7750, 2.0315).
  - 5 steps.
  - Singular values end up in about [0.7, 1.3].
  - 1.35× on the NanoGPT speedrun.
  - Embedding, head and scalar parameters use AdamW.
- Liu et al., "Muon is Scalable for LLM Training", arXiv 2502.16982: about 2× compute efficiency vs AdamW.
- The steepest descent under the spectral norm equals UVᵀ by standard duality: the dual of the spectral norm is the nuclear norm. Bernstein & Newhouse, arXiv 2409.20325.
