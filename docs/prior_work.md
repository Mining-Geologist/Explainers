# Prior work: LLM → Manim explainer videos (researched Nov 2026)

Per-paper numbers come from abstracts/READMEs, not full papers. Items marked *unverified* weren't confirmed.

## Closest analogues
- **TheoremExplainAgent** (TIGER-AI-Lab, ACL 2025): [arXiv 2502.19400](https://arxiv.org/abs/2502.19400), [repo](https://github.com/TIGER-AI-Lab/TheoremExplainAgent)
  - Pipeline: a planner writes the story and narration, then a coder writes Manim CE per scene.
  - Supporting pieces: RAG over the Manim docs, retry loops, a VLM visual fix, and Kokoro TTS through a custom manim-voiceover service.
  - Result: 93.8% render success with o3-mini, and videos up to about 10 minutes.
- **Code2Video** (NUS): [arXiv 2510.01174](https://arxiv.org/abs/2510.01174)
  - Pipeline: Planner, then Coder, then a VLM Critic that refines layout.
  - "TeachQuiz" checks whether a viewer model actually *learns* from the video.
- **OmniManim**, "See Before You Code": [arXiv 2605.15585](https://arxiv.org/abs/2605.15585)
  - Plans keyframe bounding boxes *before* writing code. This layout planning is the main source of its gains.
- **LLM2Manim**: [arXiv 2604.05266](https://arxiv.org/abs/2604.05266)
  - The only system focused on pedagogy: multimedia-learning principles plus a **symbol ledger** that keeps notation consistent.
  - Human in the loop. Animations beat slides on post-tests (d=0.67).
- **ManimTrainer**: [arXiv 2604.18364](https://arxiv.org/abs/2604.18364). Fine-tuned small models, with renderer-in-the-loop repair.
- **PhysicsSolutionAgent**: [arXiv 2601.13453](https://arxiv.org/abs/2601.13453). Its VLM frame checks often *misread* frames.

## Open source / products
- [generative-manim](https://github.com/marcelo-earth/generative-manim): single-shot clips.
- [manim-generator](https://github.com/makefinks/manim-generator): a writer and a reviewer, where the reviewer sees rendered frames.
- [Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim): numerical math checks and contact sheets.
- **TMA** ([HN](https://news.ycombinator.com/item?id=42590290)): criticised as "superficial", with factual errors and overlapping text.
- **Golpo** (YC S25): gave up on generating Manim because it was brittle and timing was bad. Users complained that scenes were wiped too fast and didn't build on each other.

## Failure modes → mitigations
| Failure | Mitigation |
|---|---|
| Hallucinated or old (manimgl) APIs | Pin the Manim CE version, few-shot good code, feed tracebacks back |
| LaTeX errors | Static checks, fix only the failing scene |
| Overlap / off-screen (biggest unsolved) | Plan the layout before coding; **geometry checks in code** (bounding boxes) on top of VLM checks |
| Voice desync | manim-voiceover `with self.voiceover()` + `run_time=tracker.duration` |
| Long-video incoherence | Shared plan, symbol/colour ledger, persistent objects |

## TTS
- **Kokoro-82M** (local, free, good quality) is the de facto choice.
- gTTS and pyttsx3 sound robotic.
- edge-tts is free but runs in the cloud.
- Piper has no integration. A custom `SpeechService` is about 50 lines.

## Where the opportunity is
Every system optimises render success and layout. **Nobody does 3b1b-style pedagogy well:**
- motivating questions;
- concrete before abstract;
- persistent objects that transform rather than get wiped;
- complexity that accumulates on screen.

That's our differentiator, and why `teaching_principles.md` matters most.
