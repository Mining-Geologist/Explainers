"""Reusable building blocks. Scenes compose these instead of raw Manim
where possible, which keeps style consistent and layout mistakes rare."""
from __future__ import annotations

import sys
from contextlib import contextmanager

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, ORIGIN,
    Arrow, Circle, Dot, Line, MathTex, Rectangle, RoundedRectangle, Text,
    VGroup, NumberPlane, config,
)

from explainer import style as S
from explainer.narration import NarratedScene


# ── Text ─────────────────────────────────────────────────────────────────
def text(s: str, size: int = S.BODY_SIZE, color: str = S.WHITE, **kw) -> Text:
    return Text(s, font=S.FONT, font_size=size, color=color, **kw)


def question_card(s: str) -> VGroup:
    """The video's driving question, pinned to the top of the frame."""
    t = text(s, S.HEADING_SIZE, S.YELLOW)
    box = RoundedRectangle(
        corner_radius=0.15, width=t.width + 0.6, height=t.height + 0.4,
        stroke_color=S.YELLOW, stroke_width=2, fill_color=S.BG, fill_opacity=0.9,
    )
    return VGroup(box, t).to_edge(UP, buff=S.EDGE_BUFF)


def title_card(title: str, subtitle: str | None = None) -> VGroup:
    g = VGroup(text(title, S.TITLE_SIZE * 1.4, S.WHITE, weight="BOLD"))
    if subtitle:
        g.add(text(subtitle, S.BODY_SIZE, S.GREY))
    return g.arrange(DOWN, buff=0.35)


def stat_card(big: str, label: str, source: str, color: str = S.YELLOW) -> VGroup:
    b = text(big, 72, color, weight="BOLD")
    l = text(label, S.BODY_SIZE, S.WHITE)
    s = text(source, 18, S.GREY)
    g = VGroup(b, l, s).arrange(DOWN, buff=0.25)
    box = RoundedRectangle(corner_radius=0.2, width=max(g.width + 0.8, 5.2),
                           height=g.height + 0.7, stroke_color=color, stroke_width=2)
    return VGroup(box, g)


# ── Geometry ─────────────────────────────────────────────────────────────
def rot(deg: float) -> np.ndarray:
    a = np.deg2rad(deg)
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def faint_plane(center=ORIGIN, unit: float = 1.0) -> NumberPlane:
    p = NumberPlane(
        x_range=[-12, 12, 1], y_range=[-8, 8, 1],
        x_length=24 * unit, y_length=16 * unit,
        background_line_style={"stroke_color": S.DIM, "stroke_width": 1, "stroke_opacity": 0.6},
        axis_config={"stroke_color": S.GREY, "stroke_width": 1.5},
    ).move_to(center)
    p.audit_skip = True  # intentionally larger than the frame
    return p


def unit_circle(center=ORIGIN, radius: float = 1.0, color: str = S.WHITE) -> VGroup:
    """Circle plus a marker dot at angle 0, so rotations are visible."""
    c = Circle(radius=radius, color=color, stroke_width=4).move_to(center)
    d = Dot(center + RIGHT * radius, color=color, radius=0.07)
    return VGroup(c, d)


def matrix_tex(m, color: str = S.WHITE, fmt: str = "{:.1f}") -> MathTex:
    rows = r" \\ ".join(" & ".join(fmt.format(v) for v in r) for r in m)
    return MathTex(r"\begin{bmatrix}" + rows + r"\end{bmatrix}", color=color)


def sigma_bars(values, max_h: float = 2.5, scale: float = 1.0, width: float = 0.6,
               color: str = S.TEAL, labels=("\\sigma_1", "\\sigma_2")) -> VGroup:
    """Bar chart of singular values. Returns VGroup(baseline, bars, labels)."""
    bars = VGroup(*[
        Rectangle(width=width, height=max(v * scale, 0.02), fill_color=color,
                  fill_opacity=0.85, stroke_width=0)
        for v in values
    ]).arrange(RIGHT, buff=0.5, aligned_edge=DOWN)
    base = Line(bars.get_corner(DOWN + LEFT) + LEFT * 0.3,
                bars.get_corner(DOWN + RIGHT) + RIGHT * 0.3, color=S.GREY)
    labs = VGroup(*[MathTex(l, color=color).scale(0.8).next_to(b, DOWN, buff=0.2)
                    for l, b in zip(labels, bars)])
    return VGroup(base, bars, labs)


def resize_bar(bar: Rectangle, h: float) -> Rectangle:
    """Target copy of a bar with new height, bottom edge fixed."""
    new = bar.copy()
    new.stretch_to_fit_height(max(h, 0.02))
    new.move_to(bar.get_bottom(), aligned_edge=DOWN)
    return new


# ── Scene base with layout audit ─────────────────────────────────────────
_TEXT_TYPES = (Text, MathTex)


def _bbox(m):
    return m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1]


class ExplainerScene(NarratedScene):
    """NarratedScene + an automatic layout audit after every beat.

    Flags text that runs off-frame or overlaps other text. Warnings go to
    stderr and media/layout_audit.log so a repair loop can read them.
    """
    audit = True

    @contextmanager
    def narrate(self, text_: str):
        with super().narrate(text_) as t:
            yield t
        if self.audit:
            self.audit_layout(label=text_[:40])

    def _leaves(self):
        out = []
        for top in self.mobjects:
            if getattr(top, "audit_skip", False):
                continue
            for m in top.get_family():
                # MathTex containers report opacity 0; their glyphs carry the fill.
                if isinstance(m, _TEXT_TYPES) and max(
                        (x.get_fill_opacity() for x in m.get_family()), default=0) > 0.05:
                    out.append(m)
        return out

    def audit_layout(self, label: str = ""):
        hw = config.frame_width / 2 - 0.05
        hh = config.frame_height / 2 - 0.05
        leaves = self._leaves()
        problems = []
        # Any visible top-level object (boxes, cards, diagrams) leaving the frame.
        # Mark intentional overflow with `mob.audit_skip = True`.
        for top in self.mobjects:
            if top.width == 0 or any(getattr(m, "audit_skip", False) for m in top.get_family()):
                continue
            l, r, b, t = _bbox(top)
            if l < -hw - 0.05 or r > hw + 0.05 or b < -hh - 0.05 or t > hh + 0.05:
                problems.append(f"OFF-FRAME: {type(top).__name__} at x[{l:.1f},{r:.1f}] y[{b:.1f},{t:.1f}]")
        for m in leaves:
            l, r, b, t = _bbox(m)
            if l < -hw or r > hw or b < -hh or t > hh:
                problems.append(f"OFF-FRAME: {type(m).__name__} '{getattr(m, 'text', getattr(m, 'tex_string', ''))[:30]}'")
        for i, a in enumerate(leaves):
            for c in leaves[i + 1:]:
                if a in c.get_family() or c in a.get_family():
                    continue
                al, ar, ab, at = _bbox(a)
                cl, cr, cb, ct = _bbox(c)
                ox = min(ar, cr) - max(al, cl)
                oy = min(at, ct) - max(ab, cb)
                if ox > 0.05 and oy > 0.05:
                    na = getattr(a, "text", getattr(a, "tex_string", ""))[:25]
                    nc = getattr(c, "text", getattr(c, "tex_string", ""))[:25]
                    problems.append(f"OVERLAP: '{na}' x '{nc}'")
        if problems:
            msg = f"[layout] {type(self).__name__} @ '{label}':\n  " + "\n  ".join(sorted(set(problems)))
            print(msg, file=sys.stderr)
            with open("media/layout_audit.log", "a") as f:
                f.write(msg + "\n")
