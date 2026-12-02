# LoRA: freeze what it knows, only learn the tiny nudge

**Target:** about 6 minutes. **Audience:** knows what a neural network layer and a matrix multiplication are; hasn't thought geometrically about matrix rank.
**Spoken text:** [`narration.py`](narration.py) is the source of truth. This file is the *visual plan*.

## The arc (see docs/teaching_principles.md §9)

| Beat | Scene | One idea |
|---|---|---|
| Hook | S1 | Adapting a giant model to many tasks raises one question: *how do you adapt it without copying the whole thing?* |
| Naive & Problem | S2 | Full fine-tuning blows up memory & storage (350 GB per task, 1.2 TB VRAM); serial adapter layers add inference latency |
| Concrete tool | S3 | What low rank means: a rank-1 matrix is one column × one row (squashes space onto a line); rank $r$ is a sum of $r$ simple pieces |
| Insight | S4 | Freeze $W_0$ and squeeze the *change* $\Delta W = BA$ through a tiny rank-$r$ bottleneck ($10^6 \to 8{,}000$) |
| Mechanics | S5 | The parallel bypass $h = W_0 x + \frac{\alpha}{r} B A x$: why $A$ is random and $B = 0$ at step 0, plus $\alpha/r$ scaling |
| Payoff mechanism | S6 | At deployment, merge $W = W_0 + \frac{\alpha}{r} BA$ for zero latency, and hot-swap 35 MB adapters on one 350 GB base |
| Objection & Deep why | S7 | "How can rank 4 match 175B weights?" → $\Delta W$ amplifies quiet, task-specific directions already inside $W_0$ (~20×) |
| Practice & Caveats | S8 | Original paper targets $W_q, W_v$; modern practice often adds MLPs; honest limits (huge shifts, multi-adapter batching) |
| Payoff & Zoom out | S9 | GPT-3 175B results (10,000× smaller, 3× less VRAM, 0 latency) and return to the opening question |

## Colour ledger (fixed for the whole video)

| Thing | Colour |
|---|---|
| Frozen pre-trained weights $W_0$ | blue (`S.BLUE`) |
| Full update $\Delta W$ / memory cost | red (`S.RED`) |
| Left factor $B$ ($d \times r$) | purple (`S.PURPLE`) |
| Right factor $A$ ($r \times k$) | pink (`S.PINK`) |
| Rank $r$ / bottleneck / amplified directions | teal (`S.TEAL`) |
| LoRA insight / merged result | yellow (`S.YELLOW`) |
| Naive serial adapters | orange (`S.ORANGE`) |
| Efficiency / speed wins | green (`S.GREEN`) |

## Visual through-line
- **S4 → S5 → S6** share one continuous visual construction: the frozen blue square $W_0$ on the left, with the parallel low-rank branch ($x \to A \to B \to +$) beside it. Each scene transforms the previous state rather than wiping the board.
- **S3** uses a concrete $4 \times 4$ rank-1 outer product (exact numbers, visual heat-map) paired with a 2D unit circle collapsing onto a single line, making "rank 1" tactile before any formula.
- **S7** visualizes singular-value bars of $W_0$ (tall general directions + quiet task-specific directions) and shows $\Delta W$ lighting up and boosting those quiet directions ~20×.

## Visual plan

### S1 Hook
1. A large blue block representing a pre-trained model (GPT-3, 175B parameters, 350 GB) in the center.
2. Small task icons/labels appear around it ("SQL", "Medical", "Code", "Legal", "Summary").
3. The question card drops in at top: **"How do you adapt a giant model without copying the whole thing?"**
4. Title card: **LoRA** — *"Low-Rank Adaptation of Large Language Models"*.

### S2 Naive approaches fail
1. Left side: **Full fine-tuning** — the 350 GB blue block clones into a stack of red-tinted copies (100 tasks = 35 TB), and a VRAM bar shoots up to 1.2 TB ("weights + gradients + Adam states").
2. Right side: **Serial adapters** — a transformer block pipeline (`Attn → FFN → Attn → FFN`) gets orange `Adapter` boxes spliced in between; a signal pulse visibly slows down with a `+ latency` badge.
3. Bottom takeaway: we want tiny storage AND zero extra inference latency.

### S3 What low rank actually means
1. Left: a 2D coordinate plane with the white unit circle. A rank-1 matrix collapses the entire circle onto a single teal line through the origin ("every output lives on one line").
2. Right: concrete $4 \times 4$ rank-1 matrix built live from one purple column $b$ (4 numbers) × one pink row $a^\top$ (4 numbers) = 16 entries, from just 8 numbers.
3. Add a second pair ($b_2 a_2^\top$): rank 2 = sum of two rank-1 grids. Generalize: rank $r$ = $B$ ($d \times r$) times $A$ ($r \times k$).

### S4 The LoRA bottleneck (Pause & Ponder)
1. A blue square $W_0$ plus a red square $\Delta W$ ($1000 \times 1000 = 1{,}000{,}000$ entries).
2. **Pause and ponder:** hold $\Delta W$ with a yellow `?` — *"Does the change really need all one million independent knobs?"*
3. Red $\Delta W$ splits and compresses (`Transform`) into two skinny strips: purple $B$ ($1000 \times 4$) and pink $A$ ($4 \times 1000$), with a teal `r = 4` bottleneck callout.
4. Parameter count comparison at bottom: `1,000,000  →  8,000` (**125× fewer** for this one layer).

### S5 How it trains (parallel bypass, init, scaling)
1. Continuity from S4: $W_0$ (frozen, marked with a snowflake/lock badge `frozen`) on the left branch; $A$ (pink) feeding up into $B$ (purple) on the right parallel branch; input $x$ at bottom splits into both and sums at `+` to produce $h$.
2. Equation builds beside it: $h = W_0 x + \frac{\alpha}{r} B A x$.
3. Initialization highlight: $A \sim \mathcal{N}(0, \sigma^2)$ (random noise heat-map) and $B = 0$ (all dark/zero grid), so at step 0, $BA = 0$ and the model starts untouched.
4. Scaling factor $\frac{\alpha}{r}$ lights up in teal: changing $r$ doesn't blow up the update size.

### S6 Zero inference latency & adapter swapping
1. Continuity from S5: the parallel $W_0$ + $BA$ branches are on screen.
2. "Training done → deploy": $B$ and $A$ multiply together into a yellow $\Delta W$, slide directly on top of $W_0$, and merge into a single blue-yellow block $W = W_0 + \frac{\alpha}{r} BA$.
3. The parallel branch disappears — same matrix shape as before, **0% extra inference latency**.
4. Zoom out to serving: one shared 350 GB base $W_0$ on the left; three tiny 35 MB adapter chips ("SQL", "Code", "Legal") cleanly swap in and out (`- B₁A₁ + B₂A₂`).

### S7 Objection: how can rank 4 possibly be enough?
1. Voiced objection centered: *"How can a rank-4 update match changing all 175 billion weights?"*
2. Objection shrinks to top. Left: bar chart of directions inside $W_0$ — a few tall blue bars (general language skills) and many small dim bars (quiet, specialized directions already learned during pre-training).
3. Right: $\Delta W$ doesn't pile onto the tall bars; instead, teal boost arrows shoot a handful of quiet directions up by **~20×** (Hu et al., §7.3).
4. Takeaway caption: *"Fine-tuning isn't rebuilding the brain — it's turning up the right dial."* (Cites Aghajanyan et al., 2020 intrinsic dimensionality + Hu et al., 2021 §7.3.)

### S8 In practice — and what's swept under the rug
1. Transformer block diagram: Attention projections $W_q, W_k, W_v, W_o$ and MLP block.
2. Original paper highlights $W_q$ and $W_v$ in yellow ($r = 4$ or $8$). Then a subtle teal outline extends to $W_k, W_o$, and MLP ("later work often adapts all linear layers too").
3. Honest caveats strip at bottom (two crisp cards):
   - **Capacity limit:** huge distribution shifts (e.g., a brand-new language) can outgrow tiny $r$.
   - **Mixed batching:** serving different adapters in the same batch can't use one merged $W$.

### S9 Payoff
1. Three stat cards from GPT-3 175B (Hu et al., 2021):
   - **10,000×** fewer trainable parameters (`350 GB → 35 MB`)
   - **3×** less training GPU memory (`1.2 TB → 350 GB`)
   - **0 ms** extra inference latency (`merged into W₀`)
2. Opening question card returns: **"How do you adapt a giant model without copying the whole thing?"**
3. Final visual: frozen blue $W_0$ + skinny purple/pink $B, A$ merging into a glowing yellow-trimmed $W$, with tagline: *"Freeze what it knows. Only learn the tiny nudge."*

## Facts and sources
- Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, Chen, "LoRA: Low-Rank Adaptation of Large Language Models", ICLR 2022. [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
  - GPT-3 175B full checkpoint (FP16): ~350 GB; full fine-tuning VRAM with Adam: ~1.2 TB → LoRA reduces VRAM by ~3× (to ~350 GB).
  - Trainable parameters reduced by 10,000×; checkpoint shrinks from 350 GB to ~35 MB; ~25% training speedup on GPT-3 175B.
  - Zero additional inference latency when merged ($W = W_0 + \frac{\alpha}{r} BA$).
  - Initialization: random Gaussian for $A$, zero for $B$, so $\Delta W = 0$ at start of training.
  - Original paper applies LoRA to attention weights (especially $W_q, W_v$) with $r \in \{1, 2, 4, 8\}$; even $r = 1$ or $4$ matches or exceeds full fine-tuning on GPT-3 175B benchmarks (WikiSQL, MNLI, SAMSum).
  - Section 7.3: comparing $\Delta W$ to $W$, the update amplifies task-specific directions that were not emphasized in $W$ by an amplification factor of ~20× for $r = 4$ (vs ~2× for $r = 64$).
- Aghajanyan, Zettlemoyer, Gupta, "Intrinsic Dimensionality Explains the Effectiveness of Language Model Fine-Tuning", ACL 2021. [arXiv:2012.13255](https://arxiv.org/abs/2012.13255)
