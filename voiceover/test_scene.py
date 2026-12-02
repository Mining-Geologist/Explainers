"""Voiceover smoke test: EXPLAINER_TTS=kokoro .venv/bin/manim -ql voiceover/test_scene.py VoiceoverTest"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from manim import *  # noqa: E402,F403
from explainer.narration import NarratedScene  # noqa: E402


class VoiceoverTest(NarratedScene):
    def construct(self):
        title = Text("Muon vs AdamW")
        with self.narrate("Today we compare Muon with AdamW, training NanoGPT.") as t:
            self.play(Write(title), run_time=t.duration * 0.5)
        eq = Text("U Σ Vᵀ  →  U Vᵀ")
        with self.narrate("Newton Schulz iterations turn the update into U times V transpose.") as t:
            self.play(ReplacementTransform(title, eq), run_time=t.duration * 0.5)
