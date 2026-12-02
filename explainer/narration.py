"""Narration contract used by every scene.

    class MyScene(NarratedScene):
        def construct(self):
            with self.narrate("Some spoken text.") as t:
                self.play(Create(x), run_time=t.duration * 0.5)
            # on exit, the scene waits out whatever narration time is left

The backend is chosen by the EXPLAINER_TTS env var:
    silent (default) - no audio; duration estimated from word count.
    kokoro           - local Kokoro-82M via kokoro-onnx (free, offline).

Other env vars (kokoro only):
    EXPLAINER_VOICE  - Kokoro voice id (default: am_michael).
    EXPLAINER_SPEED  - speaking speed multiplier (default: 1.0).

Synthesised audio is cached in voiceover/cache/ keyed by a hash of
(spoken text, voice, speed), so re-renders never re-synthesise.
Each beat also emits a subcaption, so manim writes an .srt next to the mp4.
"""
from __future__ import annotations

import hashlib
import os
import re
from contextlib import contextmanager
from pathlib import Path

from manim import Scene

WORDS_PER_SECOND = 2.6

ROOT = Path(__file__).resolve().parents[1]
VOICEOVER_DIR = ROOT / "voiceover"
MODEL_DIR = VOICEOVER_DIR / "models"
CACHE_DIR = VOICEOVER_DIR / "cache"

DEFAULT_VOICE = "am_michael"

# Applied only to the spoken text (subtitles keep the original wording).
# Kokoro already says "Muon" as MEW-on, "AdamW" as "Adam double-u" and
# "NanoGPT" as "nano G P T"; only these needed help.
PRONUNCIATIONS: list[tuple[str, str]] = [
    (r"\bSchulz\b", "Shoolts"),
    (r"\bLoRA\b", "Lora"),
]


def spoken_text(text: str) -> str:
    for pattern, repl in PRONUNCIATIONS:
        text = re.sub(pattern, repl, text)
    return text


class Tracker:
    def __init__(self, scene: Scene, duration: float):
        self.scene = scene
        self.duration = duration
        self.start = scene.renderer.time

    def elapsed(self) -> float:
        return self.scene.renderer.time - self.start

    def get_remaining_duration(self, buff: float = 0.0) -> float:
        return max(self.duration - self.elapsed() + buff, 0.0)


def estimate_duration(text: str) -> float:
    return max(len(text.split()) / WORDS_PER_SECOND, 1.0)


# --------------------------------------------------------------------------
# TTS backends: each returns (audio_path, duration_seconds)
# --------------------------------------------------------------------------

_kokoro = None


def _cache_path(*parts: str, ext: str) -> Path:
    key = hashlib.sha256("\x1f".join(parts).encode()).hexdigest()[:20]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR / f"{parts[0]}_{key}.{ext}"


def _wav_duration(path: Path) -> float:
    import soundfile as sf

    info = sf.info(str(path))
    return info.frames / info.samplerate


def synth_kokoro(text: str, voice: str | None = None, speed: float | None = None):
    global _kokoro
    voice = voice or os.environ.get("EXPLAINER_VOICE", DEFAULT_VOICE)
    speed = speed if speed is not None else float(os.environ.get("EXPLAINER_SPEED", "1.0"))
    spoken = spoken_text(text)
    path = _cache_path("kokoro", spoken, voice, f"{speed:.3f}", ext="wav")
    if not path.exists():
        import soundfile as sf
        from kokoro_onnx import Kokoro

        if _kokoro is None:
            _kokoro = Kokoro(
                str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin")
            )
        lang = "en-gb" if voice.startswith("b") else "en-us"
        samples, sr = _kokoro.create(spoken, voice=voice, speed=speed, lang=lang)
        tmp = path.with_suffix(".tmp.wav")
        sf.write(str(tmp), samples, sr)
        tmp.replace(path)
    return path, _wav_duration(path)


BACKENDS = {"kokoro": synth_kokoro}


class NarratedScene(Scene):
    # Subclasses may pin a backend; otherwise EXPLAINER_TTS decides (default silent).
    tts_backend: str | None = None

    def _backend(self) -> str:
        return (self.tts_backend or os.environ.get("EXPLAINER_TTS", "silent")).lower()

    def _add_narration_sound(self, path: Path) -> None:
        # manim drops add_sound() while renderer.skip_animations is set, and that
        # flag is left True after any play() served from the partial-movie cache
        # (it is only reset at the start of the next play). So on re-renders every
        # beat following a cached animation would lose its audio. Recompute the
        # flag the way CairoRenderer.play() does, just for this call.
        r = self.renderer
        if not hasattr(r, "_original_skipping_status"):
            self.add_sound(str(path))
            return
        from manim import config

        fw = r.file_writer
        stale = r.skip_animations
        r.skip_animations = bool(
            r._original_skipping_status
            or (fw.sections and fw.sections[-1].skip_animations)
            or fw.output_spec.is_still
            or (config.from_animation_number > 0 and r.num_plays < config.from_animation_number)
        )
        try:
            self.add_sound(str(path))
        finally:
            r.skip_animations = stale

    @contextmanager
    def narrate(self, text: str):
        backend = self._backend()
        if backend == "silent":
            duration = estimate_duration(text)
        elif backend in BACKENDS:
            path, duration = BACKENDS[backend](text)
            self._add_narration_sound(path)
        else:
            raise ValueError(f"Unknown EXPLAINER_TTS backend: {backend!r}")
        self.add_subcaption(text, duration=duration)
        tracker = Tracker(self, duration)
        yield tracker
        remaining = tracker.get_remaining_duration()
        if remaining > 0.01:
            self.wait(remaining)
