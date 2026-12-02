# Voiceover

Narration for `explainer.narration.NarratedScene`, using Kokoro-82M (local, free) through `kokoro-onnx`.

```bash
cd /Users/shrey/3b1b
.venv/bin/manim -ql videos/foo.py Scene                       # silent (default)
EXPLAINER_TTS=kokoro .venv/bin/manim -qh videos/foo.py Scene  # real voice
EXPLAINER_TTS=kokoro EXPLAINER_VOICE=bm_george EXPLAINER_SPEED=1.05 .venv/bin/manim ...
```

| env var | values | default |
|---|---|---|
| `EXPLAINER_TTS` | `silent`, `kokoro` | `silent` |
| `EXPLAINER_VOICE` | any Kokoro voice (`am_michael`, `bm_george`, `af_heart`, ...) | `am_michael` |
| `EXPLAINER_SPEED` | float | `1.0` |

- `models/`: `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub release `model-files-v1.0`.
- `cache/`: synthesised wavs keyed by hash of (spoken text, voice, speed). Re-renders reuse them. Delete the folder to force re-synthesis.
- `samples/`: the same sentence in three voices, for picking a default.
- Subtitles: each beat adds a subcaption, so manim writes `<Scene>.srt` next to the mp4.
- Pronunciation: `PRONUNCIATIONS` in `explainer/narration.py` rewrites the spoken text only; subtitles keep the original wording. Check a word with
  `.venv/bin/python -c "from kokoro_onnx import Kokoro as K; k=K('voiceover/models/kokoro-v1.0.onnx','voiceover/models/voices-v1.0.bin'); print(k.tokenizer.phonemize('Muon','en-us'))"`.
- Smoke test: `EXPLAINER_TTS=kokoro .venv/bin/manim -ql voiceover/test_scene.py VoiceoverTest`.
