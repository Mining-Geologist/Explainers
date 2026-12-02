# Shampoo: reshape the space, using rows and columns

**Target:** about 6 minutes. **Audience:** knows gradients and matrices; ideally has seen the Muon video, but doesn't need to.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan*.

## The arc (docs/teaching_principles.md §9)

| Beat | Scene | One idea |
|---|---|---|
| Hook | S1 | Downhill is not the same as towards the bottom |
| Problem | S2 | In a narrow valley the gradient points into the wall, so descent zig-zags |
| Insight | S3 | Preconditioning: reshape space so the valley becomes a round bowl, then step straight |
| Naive fix | S4 | Adam only stretches along axes, which can't fix a *tilted* valley |
| Obstacle | S5 | A full preconditioner for one 1000×1000 layer has 10¹² entries |
| Key idea | S6 | The weights are a matrix: keep L (rows) and R (columns), with L ⊗ R standing in for the giant one |
| Mechanics | S7 | W ← W − η L^{−1/4} G R^{−1/4}, and why it's a fourth root |
| Twist | S8 | With no memory, Shampoo's update collapses to UVᵀ, which is Muon |
| Practice | S9 | Roots every few hundred steps, grafting, production use, the AlgoPerf win |
| Payoff | S10 | Back to the question: Adam stretches the axes, Shampoo reshapes the space |

## Colour ledger

| Thing | Colour |
|---|---|
| Loss contours | blue |
| Gradient / gradient descent / G | red |
| Adam / diagonal | orange |
| Preconditioned step, the result | yellow |
| L (rows) | purple |
| R (columns) | pink |

## Visual through-line
One ravine, `H = R(35°) · diag(1, 12) · R(35°)ᵀ`, is used in S1–S4 and S10.
- **S3 and S10:** `H^{1/2}` turns the contours into circles; this is the whitening picture.
- **S2:** gradient descent with lr = 0.155 (about 1.86/λ_max) zig-zags.
- **S4:** the diagonal preconditioner gets the *same* stability margin (lr = 1.86/λ_max(DH)) and still zig-zags, because its condition number only drops from 12 to 10.8.
- **S7:** the "loud rows" heat map is a real computation. Thirty gradients with fixed row and column scales are accumulated into L and R, and then L^{−1/4} G R^{−1/4} is applied.

## Facts and sources
- Gupta, Koren, Singer, "Shampoo: Preconditioned Stochastic Tensor Optimization", ICML 2018. [arXiv 1802.09568](https://arxiv.org/abs/1802.09568)
  - L_t = L_{t−1} + G Gᵀ and R_t = R_{t−1} + Gᵀ G, initialised to εI.
  - W ← W − η L^{−1/4} G R^{−1/4}.
  - Order-k tensors use the exponent −1/(2k).
  - Memory is m² + n² instead of m²n².
  - Lemma 8: the full-AdaGrad matrix is ⪯ r · (L^{1/2} ⊗ R^{1/2}). This is the basis for "the square roots of L and R stand in for the giant matrix".
- Anil, Gupta, Koren, Regan, Singer, "Scalable Second Order Optimization for Deep Learning", 2020. [arXiv 2002.09018](https://arxiv.org/abs/2002.09018)
  - Inverse roots are recomputed "once every few hundred steps", asynchronously on CPU.
  - Grafting: Shampoo gives the direction, AdaGrad the magnitude.
- Anil et al., "On the Factory Floor", 2022. [arXiv 2209.05310](https://arxiv.org/abs/2209.05310): production deployment for Google search ads.
- MLCommons, AlgoPerf results, Aug 2024. [link](https://mlcommons.org/2024/08/mlc-algoperf-benchmark-competition/): Distributed Shampoo (Meta) took first place on the external tuning track, training "28% faster" than the baseline.
- Bernstein & Newhouse (2024), as quoted in [Keller Jordan's Muon post](https://kellerjordan.github.io/posts/muon/): accumulation-free Shampoo gives UVᵀ.
- Morwani et al. 2024. [arXiv 2406.17748](https://arxiv.org/abs/2406.17748): evidence for −1/2 per side, mentioned on screen as "still debated".
