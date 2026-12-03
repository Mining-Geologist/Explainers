# Did AI just crack RSA?
Native portrait. 5 chapters. Target ~125–155 seconds, hard cap 180 seconds. Fact check dated Dec 2, 2026.

## Source ledger
- Reuters, Nov 30 / updated Dec 1: https://www.reuters.com/legal/government/ai-encryption-scare-ebbs-new-security-fears-emerge-2026-11-30/ — rumor about RSA-2048; no public claim of break; November work concerns lattice cryptography.
- Steve Weis, September 2026: https://saweis.net/posts/rsa-896.html — Sept 19 challenge factorization; Claude ported existing software to GPUs and orchestrated idle compute. Up to 2,048 GPUs, about ten days and 30 GPU-years. No meaningful algorithmic runtime improvement; no impact on deployed RSA-2048 per author.
- Reuters, Nov 30: https://www.reuters.com/technology/anthropic-plans-announcement-around-security-post-quantum-encryption-sources-say-2026-11-30/ — theoretical finding, not a practical break.
- Anthropic's Nov 30 public statement (via announcement): https://www.teapaw.org/AnthropicAI/status/2127538548119339339 — four lattice papers, one asymptotically faster quantum algorithm only at impractically large parameters; slower for actual parameters.
- UK NCSC statement Dec 1: https://www.ncsc.gov.uk/sites/default/files/2026-12/NCSC-statement-on-recent-post-quantum-cryptography-research_1.pdf — no threat to standardized ML-KEM or ML-DSA from this result.

## Animation references reviewed
- 3Blue1Brown prime spirals source, https://github.com/3b1b/videos/blob/master/_2019/spirals.py — scale changes, progressive reveal, grouping and colored visual relationships. CC BY-NC-SA, reference only; no source code, assets, or distinctive scene copied.
- https://docs.manim.community/en/stable/examples.html — PointMovingOnShapes, OpeningManim: transformations, movement along paths, staggered transitions. Independently authored implementations.
- Our birthday paradox (progressive grid), normal score (same elements transform), neural network (distributed connections).
- New reusable tile array, bit blocks, chip, lattice, lock; visual-first and separate safe text zones. GPU fleet illustrative, not a count or attack recipe. Bit-block comparison is not a complexity graph. RSA explanation intentionally omits protocol implementation. Lattice diagram illustrates points, not the reported algorithm.

## QC
CheckedPortraitScene verifies text bounds and collisions after every play and at narrated beat endpoints. Fails on violations; intermediate frames still require visual review. Workflow samples contact sheets for human review. No public publishing. Source facts are date-specific.
