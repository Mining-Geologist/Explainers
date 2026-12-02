"""LoRA explainer — all scenes.

Render one:   .venv/bin/manim -ql --media_dir media/lora videos/lora/scenes.py S3_WhatIsRank
Render all:   .venv/bin/python -m explainer.build lora
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import (  # noqa: E402
    ExplainerScene, faint_plane, matrix_tex, resize_bar,
    stat_card, text, title_card, unit_circle,
)
from videos.lora.narration import NARRATION  # noqa: E402


# ── Colour ledger (see script.md) ────────────────────────────────────────
C_W0 = S.BLUE        # frozen pre-trained weights W_0
C_DW = S.RED         # full update ΔW / memory & storage cost
C_B = S.PURPLE       # left factor B (d × r)
C_A = S.PINK         # right factor A (r × k)
C_RANK = S.TEAL      # rank r / bottleneck / amplified directions
C_LORA = S.YELLOW    # LoRA insight / merged result
C_ADAPT = S.ORANGE   # naive serial adapters
C_WIN = S.GREEN      # speed / efficiency wins


# ── Shared math & visual helpers ─────────────────────────────────────────
# Concrete 2D rank-1 matrix: outer product of u=[1.3, 0.7] and v=[1.0, 0.5]
R1_U = np.array([1.3, 0.7])
R1_V = np.array([1.0, 0.5])
M_RANK1 = np.outer(R1_U, R1_V)

# Concrete 4×4 rank-1 and rank-2 examples
B_COL1 = np.array([1.6, 0.9, -1.1, 0.5])
A_ROW1 = np.array([1.0, -0.6, 1.3, 0.4])
GRID_R1 = np.outer(B_COL1, A_ROW1)

B_COL2 = np.array([-0.5, 1.3, 0.8, -1.0])
A_ROW2 = np.array([0.6, 1.1, -0.4, 1.2])
GRID_R2 = GRID_R1 + np.outer(B_COL2, A_ROW2)

_rng = np.random.default_rng(7)
A_INIT = _rng.normal(scale=0.6, size=(3, 6))
B_INIT = np.zeros((6, 3))


def caption(s: str, color: str = S.GREY, size: int = S.CAPTION_SIZE) -> Text:
    return text(s, size, color).to_edge(DOWN, buff=S.EDGE_BUFF)


def lora_question_card() -> VGroup:
    """Two-line question card sized cleanly inside the 16:9 frame."""
    t = text(
        "How do you adapt a giant model\nwithout copying the whole thing?",
        S.HEADING_SIZE - 4, S.YELLOW, line_spacing=1.15,
    )
    box = RoundedRectangle(
        corner_radius=0.15, width=t.width + 0.7, height=t.height + 0.4,
        stroke_color=S.YELLOW, stroke_width=2, fill_color=S.BG, fill_opacity=0.92,
    )
    g = VGroup(box, t)
    max_w = S.FRAME_W - 2 * S.EDGE_BUFF
    if g.width > max_w:
        g.scale_to_fit_width(max_w)
    return g.to_edge(UP, buff=S.EDGE_BUFF)


def matrix_block(w: float, h: float, color: str, label_tex: str,
                 fill_opacity: float = 0.25, label_scale: float = 1.0) -> VGroup:
    rect = RoundedRectangle(
        corner_radius=0.1, width=w, height=h,
        stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=fill_opacity,
    )
    lab = MathTex(label_tex, color=color).scale(label_scale).move_to(rect)
    return VGroup(rect, lab)


def cell_grid(values: np.ndarray, size: float = 0.36,
              pos_color: str = C_LORA, neg_color: str = C_W0,
              vmax: float | None = None) -> VGroup:
    """Heat-map grid of a 2D array (or 1D column/row reshaped to 2D)."""
    arr = np.atleast_2d(values)
    vmax = vmax if vmax is not None else max(float(np.abs(arr).max()), 1e-6)
    g = VGroup()
    rows, cols = arr.shape
    for i in range(rows):
        for j in range(cols):
            v = arr[i, j]
            sq = Square(
                side_length=size, stroke_width=1, stroke_color=S.DIM,
                fill_color=pos_color if v >= 0 else neg_color,
                fill_opacity=min(abs(v) / vmax, 1.0) * 0.9,
            )
            sq.move_to(RIGHT * j * size + DOWN * i * size)
            g.add(sq)
    g.center()
    return g


def build_bypass_diagram(center_x: float = -2.9) -> dict:
    """Shared parallel W_0 + BA bypass layout used across S5 and S6 for continuity."""
    w0_pos = np.array([center_x - 1.35, -0.25, 0.0])
    a_pos = np.array([center_x + 1.35, -1.05, 0.0])
    b_pos = np.array([center_x + 1.35, 0.55, 0.0])
    x_pos = np.array([center_x, -2.55, 0.0])
    plus_pos = np.array([center_x, 1.95, 0.0])
    h_pos = np.array([center_x, 2.95, 0.0])

    w0_box = RoundedRectangle(
        corner_radius=0.12, width=1.9, height=1.9,
        stroke_color=C_W0, stroke_width=3, fill_color=C_W0, fill_opacity=0.22,
    ).move_to(w0_pos)
    w0_lab = MathTex("W_0", color=C_W0).scale(1.15).move_to(w0_pos + UP * 0.18)
    w0_tag = text("frozen", 18, S.GREY).move_to(w0_pos + DOWN * 0.45)
    w0_grp = VGroup(w0_box, w0_lab, w0_tag)

    # A (wide -> narrow upward trapezoid) and B (narrow -> wide upward trapezoid)
    a_poly = Polygon(
        a_pos + np.array([-0.95, -0.45, 0]),
        a_pos + np.array([0.95, -0.45, 0]),
        a_pos + np.array([0.32, 0.45, 0]),
        a_pos + np.array([-0.32, 0.45, 0]),
        stroke_color=C_A, stroke_width=3, fill_color=C_A, fill_opacity=0.25,
    )
    a_lab = MathTex("A", color=C_A).scale(1.0).move_to(a_pos + DOWN * 0.05)
    a_grp = VGroup(a_poly, a_lab)

    b_poly = Polygon(
        b_pos + np.array([-0.32, -0.45, 0]),
        b_pos + np.array([0.32, -0.45, 0]),
        b_pos + np.array([0.95, 0.45, 0]),
        b_pos + np.array([-0.95, 0.45, 0]),
        stroke_color=C_B, stroke_width=3, fill_color=C_B, fill_opacity=0.25,
    )
    b_lab = MathTex("B", color=C_B).scale(1.0).move_to(b_pos + UP * 0.05)
    b_grp = VGroup(b_poly, b_lab)

    neck_mid = (a_pos + b_pos) / 2
    neck_lab = MathTex("r", color=C_RANK).scale(0.85).next_to(neck_mid, RIGHT, buff=0.55)

    x_lab = MathTex("x", color=S.WHITE).scale(1.1).move_to(x_pos)
    plus_circ = Circle(radius=0.28, stroke_color=C_LORA, stroke_width=3,
                       fill_color=S.BG, fill_opacity=1.0).move_to(plus_pos)
    plus_sym = MathTex("+", color=C_LORA).scale(1.0).move_to(plus_pos)
    plus_grp = VGroup(plus_circ, plus_sym)
    h_lab = MathTex("h", color=C_LORA).scale(1.1).move_to(h_pos)

    # Connecting arrows
    arr_x_w0 = Arrow(x_pos + UP * 0.25 + LEFT * 0.15, w0_box.get_bottom(), buff=0.1,
                     color=C_W0, stroke_width=3, max_tip_length_to_length_ratio=0.18)
    arr_x_a = Arrow(x_pos + UP * 0.25 + RIGHT * 0.15, a_poly.get_bottom(), buff=0.1,
                    color=C_A, stroke_width=3, max_tip_length_to_length_ratio=0.18)
    arr_a_b = Arrow(a_poly.get_top(), b_poly.get_bottom(), buff=0.06,
                    color=C_RANK, stroke_width=3, max_tip_length_to_length_ratio=0.35)
    arr_w0_p = Arrow(w0_box.get_top(), plus_circ.get_bottom() + LEFT * 0.12, buff=0.1,
                     color=C_W0, stroke_width=3, max_tip_length_to_length_ratio=0.18)
    arr_b_p = Arrow(b_poly.get_top(), plus_circ.get_bottom() + RIGHT * 0.12, buff=0.1,
                    color=C_B, stroke_width=3, max_tip_length_to_length_ratio=0.18)
    arr_p_h = Arrow(plus_circ.get_top(), h_pos + DOWN * 0.28, buff=0.08,
                    color=C_LORA, stroke_width=3, max_tip_length_to_length_ratio=0.35)

    return {
        "w0": w0_grp, "a": a_grp, "b": b_grp, "neck": neck_lab,
        "x": x_lab, "plus": plus_grp, "h": h_lab,
        "arr_x_w0": arr_x_w0, "arr_x_a": arr_x_a, "arr_a_b": arr_a_b,
        "arr_w0_p": arr_w0_p, "arr_b_p": arr_b_p, "arr_p_h": arr_p_h,
        "w0_pos": w0_pos, "a_pos": a_pos, "b_pos": b_pos,
    }


# ═════════════════════════════════════════════════════════════════════════
class S1_Hook(ExplainerScene):
    def construct(self):
        n = NARRATION["S1_Hook"]

        # Giant pre-trained model block in center
        base_rect = RoundedRectangle(
            corner_radius=0.2, width=3.4, height=2.6,
            stroke_color=C_W0, stroke_width=4, fill_color=C_W0, fill_opacity=0.22,
        )
        grid_lines = VGroup()
        for k in np.linspace(-1.2, 1.2, 5):
            grid_lines.add(Line(UP * 1.2 + RIGHT * k, DOWN * 1.2 + RIGHT * k,
                                stroke_color=C_W0, stroke_width=1, stroke_opacity=0.25))
        for k in np.linspace(-0.85, 0.85, 4):
            grid_lines.add(Line(LEFT * 1.6 + UP * k, RIGHT * 1.6 + UP * k,
                                stroke_color=C_W0, stroke_width=1, stroke_opacity=0.25))
        bg_mid = BackgroundRectangle(
            Rectangle(width=2.8, height=1.7), fill_color=S.BG, fill_opacity=0.72, buff=0.0,
        )
        m_title = text("GPT-3", S.HEADING_SIZE, S.WHITE, weight="BOLD")
        m_sub1 = text("175B parameters", S.CAPTION_SIZE, C_W0)
        m_sub2 = text("350 GB", S.BODY_SIZE, C_LORA, weight="BOLD")
        m_labels = VGroup(m_title, m_sub1, m_sub2).arrange(DOWN, buff=0.14)
        model = VGroup(base_rect, grid_lines, bg_mid, m_labels).move_to(DOWN * 0.2)

        with self.narrate(n[0]):
            self.play(DrawBorderThenFill(base_rect), FadeIn(grid_lines), run_time=1.3)
            self.play(FadeIn(bg_mid), FadeIn(m_labels, shift=UP * 0.15), run_time=1.1)

        # Task chips around the model
        task_specs = [
            ("SQL queries", LEFT * 4.5 + UP * 1.2),
            ("Medical notes", RIGHT * 4.5 + UP * 1.2),
            ("Code review", LEFT * 4.5 + DOWN * 1.6),
            ("Legal contracts", RIGHT * 4.5 + DOWN * 1.6),
        ]
        tasks = VGroup()
        arrows = VGroup()
        for name, pos in task_specs:
            t = text(name, S.CAPTION_SIZE, S.WHITE)
            r = RoundedRectangle(
                corner_radius=0.14, width=t.width + 0.5, height=t.height + 0.35,
                stroke_color=C_RANK, stroke_width=2, fill_color=S.BG, fill_opacity=0.9,
            )
            chip = VGroup(r, t).move_to(pos)
            tasks.add(chip)
            start = base_rect.get_left() if pos[0] < 0 else base_rect.get_right()
            end = r.get_right() if pos[0] < 0 else r.get_left()
            arrows.add(DashedLine(start, end, color=C_RANK, stroke_width=2))

        more = text("… and 96 more tasks", S.CAPTION_SIZE, S.GREY).to_edge(DOWN, buff=S.EDGE_BUFF)
        with self.narrate(n[1]):
            self.play(
                LaggedStart(*[AnimationGroup(Create(a), FadeIn(tk, scale=0.85))
                              for a, tk in zip(arrows, tasks)], lag_ratio=0.3),
                run_time=2.6,
            )
            self.play(FadeIn(more), run_time=0.6)

        q = lora_question_card()
        with self.narrate(n[2]):
            self.play(
                FadeOut(more),
                VGroup(model, tasks, arrows).animate.scale(0.75).shift(DOWN * 0.75),
                run_time=0.9,
            )
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.2)

        title = title_card("LoRA", "Low-Rank Adaptation of Large Language Models")
        title.move_to(DOWN * 0.35)
        with self.narrate(n[3]):
            self.play(FadeOut(VGroup(model, tasks, arrows)), run_time=0.8)
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.3)
        self.play(FadeOut(VGroup(q, title)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S2_NaiveFail(ExplainerScene):
    def construct(self):
        n = NARRATION["S2_NaiveFail"]

        # Divider between left (Full fine-tuning) and right (Serial adapters)
        div = DashedLine(UP * 3.1, DOWN * 2.4, color=S.DIM, stroke_width=2)

        # Left side: Full fine-tuning
        h_left = text("1. Full fine-tuning", S.BODY_SIZE, C_DW, weight="BOLD")
        h_left.move_to(LEFT * 3.5 + UP * 3.1)

        base_copy = RoundedRectangle(
            corner_radius=0.12, width=2.2, height=1.35,
            stroke_color=C_W0, stroke_width=3, fill_color=C_W0, fill_opacity=0.28,
        ).move_to(LEFT * 4.0 + UP * 1.35)
        base_lab = text("350 GB", S.CAPTION_SIZE, S.WHITE).move_to(base_copy)

        clones = VGroup()
        for k in range(1, 5):
            bg_c = RoundedRectangle(
                corner_radius=0.12, width=2.2, height=1.35,
                stroke_width=0, fill_color=S.BG, fill_opacity=0.92,
            ).move_to(base_copy.get_center() + RIGHT * 0.36 * k + DOWN * 0.14 * k)
            c = RoundedRectangle(
                corner_radius=0.12, width=2.2, height=1.35,
                stroke_color=C_DW, stroke_width=2.5, fill_color=C_DW, fill_opacity=0.22,
            ).move_to(bg_c)
            clones.add(VGroup(bg_c, c))
        clone_lab = text("350 GB", S.CAPTION_SIZE, C_DW).move_to(clones[-1])
        storage_note = text("100 tasks  =  35 TB storage", S.CAPTION_SIZE, C_DW)
        storage_note.move_to(LEFT * 3.5 + DOWN * 0.35)

        with self.narrate(n[0]):
            self.play(FadeIn(h_left), DrawBorderThenFill(base_copy), FadeIn(base_lab), run_time=1.1)
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.25) for c in clones], lag_ratio=0.2),
                      FadeIn(clone_lab), run_time=1.5)
            self.play(FadeIn(storage_note, shift=UP * 0.15), run_time=0.8)

        # VRAM bar under full fine-tuning (blue = 350 GB weights, red = +850 GB grads & Adam states)
        vram_title = text("Training GPU memory (Adam)", 20, S.GREY).move_to(LEFT * 3.5 + DOWN * 1.1)
        bar_bg = Rectangle(width=5.0, height=0.45, stroke_color=S.DIM, stroke_width=2,
                           fill_color=S.DIM, fill_opacity=0.2).move_to(LEFT * 3.5 + DOWN * 1.6)
        bar_w = Rectangle(width=1.45, height=0.45, stroke_width=0,
                          fill_color=C_W0, fill_opacity=0.9).align_to(bar_bg, LEFT).match_y(bar_bg)
        bar_extra = Rectangle(width=3.55, height=0.45, stroke_width=0,
                              fill_color=C_DW, fill_opacity=0.85).next_to(bar_w, RIGHT, buff=0).match_y(bar_bg)
        vram_val = text("1.2 TB  (weights + grads + states)", 20, C_DW).next_to(bar_bg, DOWN, buff=0.2)

        with self.narrate(n[1]):
            self.play(FadeIn(vram_title), Create(bar_bg), FadeIn(bar_w), run_time=0.9)
            self.play(GrowFromEdge(bar_extra, LEFT), FadeIn(vram_val), run_time=1.4)

        # Right side: Serial adapters
        h_right = text("2. Serial adapters", S.BODY_SIZE, C_ADAPT, weight="BOLD")
        h_right.move_to(RIGHT * 3.5 + UP * 3.1)

        def blk(lbl, col, w=1.05):
            r = RoundedRectangle(corner_radius=0.1, width=w, height=0.85,
                                 stroke_color=col, stroke_width=2.5,
                                 fill_color=col, fill_opacity=0.25)
            t = text(lbl, 18, S.WHITE).move_to(r)
            return VGroup(r, t)

        b1 = blk("Attn", C_W0)
        b2 = blk("FFN", C_W0)
        b3 = blk("Attn", C_W0)
        orig_pipe = VGroup(b1, b2, b3).arrange(RIGHT, buff=0.55).move_to(RIGHT * 3.5 + UP * 1.1)

        a1 = blk("Adp", C_ADAPT, w=0.72)
        a2 = blk("Adp", C_ADAPT, w=0.72)
        target_pipe = VGroup(b1.copy(), a1, b2.copy(), a2, b3.copy()).arrange(RIGHT, buff=0.18)
        target_pipe.move_to(RIGHT * 3.5 + UP * 1.1)

        with self.narrate(n[2]):
            self.play(Create(div), FadeIn(h_right), FadeIn(orig_pipe), run_time=1.1)
            self.play(
                b1.animate.move_to(target_pipe[0]),
                b2.animate.move_to(target_pipe[2]),
                b3.animate.move_to(target_pipe[4]),
                FadeIn(a1, shift=DOWN * 0.4),
                FadeIn(a2, shift=DOWN * 0.4),
                run_time=1.5,
            )

        # Token travelling sequentially through the stretched pipeline
        track = Line(target_pipe.get_left() + LEFT * 0.2, target_pipe.get_right() + RIGHT * 0.2,
                     color=S.GREY, stroke_width=2).next_to(target_pipe, DOWN, buff=0.55)
        tok = Dot(track.get_start(), radius=0.11, color=C_LORA)
        delay_badge = text("extra sequential layers  →  slower inference", 21, C_ADAPT)
        delay_badge.next_to(track, DOWN, buff=0.45)

        with self.narrate(n[3]):
            self.play(Create(track), FadeIn(tok), run_time=0.5)
            # Slow down visually as token passes each adapter
            p_a1 = np.array([a1.get_x(), track.get_y(), 0])
            p_a2 = np.array([a2.get_x(), track.get_y(), 0])
            self.play(tok.animate.move_to(p_a1), run_time=0.5)
            self.play(Indicate(a1, color=C_DW, scale_factor=1.15), run_time=0.6)
            self.play(tok.animate.move_to(p_a2), run_time=0.6)
            self.play(Indicate(a2, color=C_DW, scale_factor=1.15), run_time=0.6)
            self.play(tok.animate.move_to(track.get_end()), FadeIn(delay_badge), run_time=0.7)

        goal = text("Goal: tiny files to store  +  zero extra inference latency", S.BODY_SIZE - 2, C_LORA)
        goal_box = RoundedRectangle(
            corner_radius=0.12, width=goal.width + 0.6, height=goal.height + 0.3,
            stroke_color=C_LORA, stroke_width=2, fill_color=S.BG, fill_opacity=0.95,
        )
        goal_grp = VGroup(goal_box, goal).to_edge(DOWN, buff=S.EDGE_BUFF)
        with self.narrate(n[4]):
            self.play(FadeIn(goal_grp, shift=UP * 0.25), run_time=1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S3_WhatIsRank(ExplainerScene):
    def construct(self):
        n = NARRATION["S3_WhatIsRank"]
        head = text("What does matrix rank mean?", S.HEADING_SIZE, S.WHITE).to_edge(UP, buff=S.EDGE_BUFF)

        stage_c = LEFT * 3.5 + DOWN * 0.35
        unit = 1.1
        plane = faint_plane(stage_c, unit)
        circ = unit_circle(stage_c, unit)
        spokes = VGroup(*[
            Line(stage_c, stage_c + unit * np.array([np.cos(a), np.sin(a), 0]),
                 color=S.WHITE, stroke_width=2, stroke_opacity=0.55)
            for a in np.linspace(0, TAU, 12, endpoint=False)
        ])
        bg_head = BackgroundRectangle(head, fill_color=S.BG, fill_opacity=0.88, buff=0.15)

        with self.narrate(n[0]):
            self.play(FadeIn(plane), FadeIn(bg_head), FadeIn(head), run_time=1.0)
            self.play(Create(circ[0]), FadeIn(circ[1]),
                      LaggedStart(*[Create(s) for s in spokes], lag_ratio=0.05), run_time=1.2)

        stage = VGroup(circ, spokes)
        u_dir = np.array([R1_U[0], R1_U[1], 0.0])
        u_dir = u_dir / np.linalg.norm(u_dir)
        span_line = Line(stage_c - 2.3 * u_dir, stage_c + 2.3 * u_dir,
                         color=C_RANK, stroke_width=4, stroke_opacity=0.85)
        r1_cap = text("rank 1: every output lands on one line", 22, C_RANK)
        r1_cap.move_to(LEFT * 3.5 + DOWN * 3.15)
        r1_bg = BackgroundRectangle(r1_cap, fill_color=S.BG, fill_opacity=0.9, buff=0.12)

        with self.narrate(n[1]):
            self.play(circ[0].animate.set_color(C_RANK), run_time=0.4)
            self.play(ApplyMatrix(M_RANK1, stage, about_point=stage_c), run_time=2.2)
            self.play(Create(span_line), FadeIn(r1_bg), FadeIn(r1_cap), run_time=1.0)

        # Right side panel (opaque backing over the faint plane)
        panel = RoundedRectangle(
            corner_radius=0.18, width=6.6, height=5.4,
            stroke_color=S.DIM, stroke_width=2, fill_color=S.BG, fill_opacity=0.95,
        ).move_to(RIGHT * 3.3 + DOWN * 0.35)

        col_g = cell_grid(B_COL1.reshape(4, 1), size=0.42, pos_color=C_B, neg_color=C_W0, vmax=1.8)
        row_g = cell_grid(A_ROW1.reshape(1, 4), size=0.42, pos_color=C_A, neg_color=C_W0, vmax=1.8)
        out_g = cell_grid(GRID_R1, size=0.42, pos_color=C_RANK, neg_color=C_W0, vmax=2.2)
        times_s = MathTex(r"\times", color=S.WHITE).scale(0.95)
        eq_s = MathTex("=", color=S.WHITE).scale(0.95)
        expr = VGroup(col_g, times_s, row_g, eq_s, out_g).arrange(RIGHT, buff=0.25)
        expr.move_to(panel.get_center() + UP * 0.35)

        col_lab = MathTex("b", color=C_B).scale(0.9).next_to(col_g, DOWN, buff=0.2)
        row_lab = MathTex(r"a^{\top}", color=C_A).scale(0.9).next_to(row_g, DOWN, buff=0.2)
        out_lab = text("4 × 4", 20, C_RANK).next_to(out_g, DOWN, buff=0.2)
        count_r1 = text("4 + 4 = 8 numbers  →  16 entries", 22, S.WHITE)
        count_r1.move_to(panel.get_center() + DOWN * 1.85)

        with self.narrate(n[2]):
            self.play(FadeIn(panel), run_time=0.5)
            self.play(FadeIn(col_g), FadeIn(col_lab), FadeIn(times_s),
                      FadeIn(row_g), FadeIn(row_lab), FadeIn(eq_s), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(sq, scale=0.6) for sq in out_g], lag_ratio=0.04),
                      FadeIn(out_lab), run_time=1.3)
            self.play(FadeIn(count_r1, shift=UP * 0.15), run_time=0.8)

        # Generalize: rank r = B (d × r) × A (r × k)
        B_rect = matrix_block(0.55, 2.0, C_B, "B", label_scale=0.95)
        A_rect = matrix_block(2.0, 0.55, C_A, "A", label_scale=0.95)
        M_rect = matrix_block(2.0, 2.0, C_RANK, r"BA", label_scale=1.05)
        gen = VGroup(B_rect, MathTex(r"\times", color=S.WHITE), A_rect,
                     MathTex("=", color=S.WHITE), M_rect).arrange(RIGHT, buff=0.22)
        gen.move_to(panel.get_center() + UP * 0.3)
        b_dim = MathTex(r"d \times r", color=C_B).scale(0.75).next_to(B_rect, DOWN, buff=0.18)
        a_dim = MathTex(r"r \times k", color=C_A).scale(0.75).next_to(A_rect, DOWN, buff=0.18)
        m_dim = MathTex(r"d \times k", color=C_RANK).scale(0.75).next_to(M_rect, DOWN, buff=0.18)
        gen_note = text("rank ≤ r:  sum of r simple pieces", 22, C_LORA)
        gen_note.move_to(panel.get_center() + DOWN * 1.85)

        with self.narrate(n[3]):
            self.play(
                FadeOut(VGroup(expr, col_lab, row_lab, out_lab, count_r1)),
                run_time=0.6,
            )
            self.play(FadeIn(gen), FadeIn(b_dim, a_dim, m_dim), run_time=1.2)
            self.play(FadeIn(gen_note, shift=UP * 0.15), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S4_Bottleneck(ExplainerScene):
    def construct(self):
        n = NARRATION["S4_Bottleneck"]

        # W_0 + ΔW
        w0 = matrix_block(2.3, 2.3, C_W0, "W_0", label_scale=1.25).move_to(LEFT * 3.1 + UP * 0.45)
        w0_dim = text("1000 × 1000", 22, C_W0).next_to(w0, DOWN, buff=0.22)
        plus = MathTex("+", color=S.WHITE).scale(1.4).move_to(LEFT * 1.15 + UP * 0.45)
        dw = matrix_block(2.3, 2.3, C_DW, r"\Delta W", label_scale=1.25).move_to(RIGHT * 0.8 + UP * 0.45)
        dw_dim = text("1,000,000 entries", 22, C_DW).next_to(dw, DOWN, buff=0.22)

        with self.narrate(n[0]):
            self.play(DrawBorderThenFill(w0[0]), Write(w0[1]), FadeIn(w0_dim), run_time=1.2)
            self.play(FadeIn(plus), DrawBorderThenFill(dw[0]), Write(dw[1]), FadeIn(dw_dim), run_time=1.3)

        # Pause and ponder
        qm = text("?", 96, C_LORA, weight="BOLD").next_to(dw, RIGHT, buff=0.7)
        ponder_cap = caption("Do all 1,000,000 knobs really need to move independently?", C_LORA)
        with self.narrate(n[1]):
            self.play(FadeIn(qm, scale=0.5), FadeIn(ponder_cap), run_time=0.9)
            self.wait(S.PONDER)

        # Freeze W_0 and factor ΔW -> B (tall) × A (wide)
        frozen_badge = VGroup(
            RoundedRectangle(corner_radius=0.08, width=1.25, height=0.42,
                             stroke_color=C_W0, stroke_width=2, fill_color=S.BG, fill_opacity=0.92),
            text("frozen", 18, C_W0),
        ).next_to(w0, UP, buff=0.18)

        B_blk = matrix_block(0.55, 2.3, C_B, "B", label_scale=1.0).move_to(RIGHT * 0.25 + UP * 0.45)
        times_ba = MathTex(r"\times", color=S.WHITE).scale(1.0).next_to(B_blk, RIGHT, buff=0.25)
        A_blk = matrix_block(2.3, 0.55, C_A, "A", label_scale=1.0).next_to(times_ba, RIGHT, buff=0.25)

        b_sub = text("1000 × 4", 20, C_B).next_to(B_blk, DOWN, buff=0.22)
        a_sub = text("4 × 1000", 20, C_A).next_to(A_blk, DOWN, buff=0.22)
        r_tag = MathTex("r = 4", color=C_RANK).scale(1.0).next_to(A_blk, UP, buff=0.35)

        with self.narrate(n[2]):
            self.play(FadeOut(qm, ponder_cap, dw_dim), FadeIn(frozen_badge, shift=DOWN * 0.15), run_time=0.8)
            self.play(
                ReplacementTransform(dw, VGroup(B_blk, A_blk)),
                FadeIn(times_ba), FadeIn(r_tag, shift=DOWN * 0.15),
                run_time=1.8,
            )

        # Parameter savings
        comp = MathTex(
            r"1{,}000{,}000", r"\;\longrightarrow\;", r"4{,}000 + 4{,}000 = 8{,}000",
        ).scale(0.95).move_to(DOWN * 2.05)
        comp[0].set_color(C_DW)
        comp[2].set_color(C_WIN)
        win_badge = text("125× fewer parameters for this one layer", S.BODY_SIZE - 4, C_WIN)
        win_badge.to_edge(DOWN, buff=S.EDGE_BUFF)

        with self.narrate(n[3]):
            self.play(FadeIn(b_sub), FadeIn(a_sub), run_time=0.8)
            self.play(Write(comp), run_time=1.3)
            self.play(FadeIn(win_badge, shift=UP * 0.15), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S5_HowItTrains(ExplainerScene):
    def construct(self):
        n = NARRATION["S5_HowItTrains"]
        d = build_bypass_diagram(center_x=-2.9)

        eq = MathTex("h", "=", "W_0", "x", "+", r"\frac{\alpha}{r}", "B", "A", "x").scale(1.15)
        eq[0].set_color(C_LORA)
        eq[2].set_color(C_W0)
        eq[5].set_color(C_RANK)
        eq[6].set_color(C_B)
        eq[7].set_color(C_A)
        eq.move_to(RIGHT * 3.15 + UP * 2.1)

        with self.narrate(n[0]):
            self.play(
                FadeIn(d["w0"], d["x"], d["plus"], d["h"]),
                Create(d["arr_x_w0"]), Create(d["arr_w0_p"]), Create(d["arr_p_h"]),
                run_time=1.2,
            )
            self.play(
                FadeIn(d["a"], d["b"], d["neck"]),
                Create(d["arr_x_a"]), Create(d["arr_a_b"]), Create(d["arr_b_p"]),
                run_time=1.2,
            )
            # Pulse two dots up the parallel branches
            dot_l = Dot(d["x"].get_center(), radius=0.08, color=C_W0)
            dot_r = Dot(d["x"].get_center(), radius=0.08, color=C_A)
            self.play(
                MoveAlongPath(dot_l, VMobject().set_points_as_corners([
                    d["x"].get_center(), d["w0_pos"], d["plus"].get_center(),
                ])),
                MoveAlongPath(dot_r, VMobject().set_points_as_corners([
                    d["x"].get_center(), d["a_pos"], d["b_pos"], d["plus"].get_center(),
                ])),
                Write(eq),
                run_time=1.8,
            )
            self.play(FadeOut(dot_l, dot_r), run_time=0.3)

        # Initialization at step 0: A ~ N(0, σ²), B = 0
        a_grid = cell_grid(A_INIT, size=0.28, pos_color=C_A, neg_color=C_W0, vmax=1.2)
        b_grid = cell_grid(B_INIT, size=0.28, pos_color=C_B, neg_color=C_W0, vmax=1.0)
        a_init_lab = MathTex(r"A \sim \mathcal{N}(0,\sigma^2)", color=C_A).scale(0.8)
        b_init_lab = MathTex(r"B = 0", color=C_B).scale(0.8)
        a_col = VGroup(a_init_lab, a_grid).arrange(DOWN, buff=0.22)
        b_col = VGroup(b_init_lab, b_grid).arrange(DOWN, buff=0.22)
        init_row = VGroup(a_col, b_col).arrange(RIGHT, buff=0.85, aligned_edge=UP)
        init_row.move_to(RIGHT * 3.15 + DOWN * 0.2)

        with self.narrate(n[1]):
            self.play(FadeIn(a_col, shift=UP * 0.2), Indicate(d["a"], color=C_A), run_time=1.2)
            self.play(FadeIn(b_col, shift=UP * 0.2), Indicate(d["b"], color=C_B), run_time=1.2)

        zero_note = MathTex(r"\text{Step 0:}\quad BA = 0 \;\Longrightarrow\; h = W_0 x", color=C_LORA).scale(0.8)
        zero_note.next_to(init_row, DOWN, buff=0.45)
        with self.narrate(n[2]):
            self.play(Write(zero_note), run_time=1.2)
            self.play(Indicate(d["w0"], color=C_LORA, scale_factor=1.05), run_time=1.0)

        scale_note = text("α/r keeps the update scale steady\nwhen you change rank r",
                          22, C_RANK, line_spacing=1.15)
        scale_note.move_to(RIGHT * 3.15 + DOWN * 0.5)
        with self.narrate(n[3]):
            self.play(FadeOut(init_row, zero_note), run_time=0.6)
            self.play(Circumscribe(eq[5], color=C_RANK), FadeIn(scale_note, shift=UP * 0.2), run_time=1.5)
        # Keep bypass diagram on screen for continuity into S6 (fade out right side only)
        self.play(FadeOut(eq, scale_note), run_time=0.6)


# ═════════════════════════════════════════════════════════════════════════
class S6_ZeroLatency(ExplainerScene):
    def construct(self):
        n = NARRATION["S6_ZeroLatency"]
        d = build_bypass_diagram(center_x=-2.9)
        bypass_all = VGroup(
            d["w0"], d["a"], d["b"], d["neck"], d["x"], d["plus"], d["h"],
            d["arr_x_w0"], d["arr_x_a"], d["arr_a_b"],
            d["arr_w0_p"], d["arr_b_p"], d["arr_p_h"],
        )
        self.add(bypass_all)  # continuity: exactly where S5 left off

        deploy_tag = text("Training done  →  deploy", S.BODY_SIZE, C_LORA)
        deploy_tag.move_to(RIGHT * 3.15 + UP * 2.3)
        with self.narrate(n[0]):
            self.play(FadeIn(deploy_tag, shift=DOWN * 0.2), run_time=1.0)

        merge_eq = MathTex("W", "=", "W_0", "+", r"\frac{\alpha}{r}", "B", "A").scale(1.2)
        merge_eq[0].set_color(C_LORA)
        merge_eq[2].set_color(C_W0)
        merge_eq[4].set_color(C_RANK)
        merge_eq[5].set_color(C_B)
        merge_eq[6].set_color(C_A)
        merge_eq.move_to(RIGHT * 3.15 + UP * 0.7)

        # Multiply B and A into a yellow ΔW box of the same size as W_0
        dw_merged = RoundedRectangle(
            corner_radius=0.12, width=1.9, height=1.9,
            stroke_color=C_LORA, stroke_width=3, fill_color=C_LORA, fill_opacity=0.28,
        ).move_to((d["a_pos"] + d["b_pos"]) / 2)
        dw_lab = MathTex(r"\tfrac{\alpha}{r}BA", color=C_LORA).scale(0.95).move_to(dw_merged)
        dw_grp = VGroup(dw_merged, dw_lab)

        with self.narrate(n[1]):
            self.play(Write(merge_eq), run_time=1.2)
            self.play(
                FadeOut(d["neck"], d["arr_a_b"]),
                ReplacementTransform(VGroup(d["a"], d["b"]), dw_grp),
                run_time=1.4,
            )

        # Slide ΔW onto W_0, merge into one single W matrix, remove bypass arrows
        merged_box = RoundedRectangle(
            corner_radius=0.12, width=1.9, height=1.9,
            stroke_color=C_LORA, stroke_width=4, fill_color=C_W0, fill_opacity=0.35,
        ).move_to(d["w0_pos"])
        merged_lab = MathTex("W", color=C_LORA).scale(1.3).move_to(d["w0_pos"])
        merged_grp = VGroup(merged_box, merged_lab)

        arr_x_m = Arrow(d["x"].get_center() + UP * 0.28, merged_box.get_bottom(), buff=0.1,
                        color=S.WHITE, stroke_width=3, max_tip_length_to_length_ratio=0.18)
        arr_m_h = Arrow(merged_box.get_top(), d["h"].get_center() + DOWN * 0.28, buff=0.1,
                        color=C_LORA, stroke_width=3, max_tip_length_to_length_ratio=0.18)

        zero_txt = text("0 ms extra inference latency", S.BODY_SIZE - 4, C_WIN, weight="BOLD")
        zero_badge = VGroup(
            RoundedRectangle(corner_radius=0.14, width=zero_txt.width + 0.65, height=zero_txt.height + 0.45,
                             stroke_color=C_WIN, stroke_width=3, fill_color=C_WIN, fill_opacity=0.14),
            zero_txt,
        ).move_to(RIGHT * 3.15 + DOWN * 0.9)

        with self.narrate(n[2]):
            self.play(
                FadeOut(d["arr_x_a"], d["arr_b_p"], d["plus"], d["arr_x_w0"], d["arr_w0_p"], d["arr_p_h"]),
                dw_grp.animate.move_to(d["w0_pos"]),
                run_time=1.3,
            )
            self.play(
                ReplacementTransform(VGroup(d["w0"], dw_grp), merged_grp),
                d["x"].animate.set_x(d["w0_pos"][0]),
                d["h"].animate.set_x(d["w0_pos"][0]),
                run_time=0.9,
            )
            arr_x_m.put_start_and_end_on(
                np.array([d["w0_pos"][0], d["x"].get_y() + 0.3, 0]),
                merged_box.get_bottom() + DOWN * 0.08,
            )
            arr_m_h.put_start_and_end_on(
                merged_box.get_top() + UP * 0.08,
                np.array([d["w0_pos"][0], d["h"].get_y() - 0.3, 0]),
            )
            self.play(Create(arr_x_m), Create(arr_m_h), FadeIn(zero_badge, shift=UP * 0.2), run_time=1.0)

        # Beat 3: Production adapter swapping
        shared = RoundedRectangle(
            corner_radius=0.18, width=3.1, height=2.4,
            stroke_color=C_W0, stroke_width=4, fill_color=C_W0, fill_opacity=0.22,
        ).move_to(LEFT * 3.1 + UP * 0.2)
        shared_lab = VGroup(
            text("Shared base W₀", S.BODY_SIZE - 4, S.WHITE),
            text("350 GB  (in GPU)", S.CAPTION_SIZE, C_W0),
        ).arrange(DOWN, buff=0.15).move_to(shared)
        shared_grp = VGroup(shared, shared_lab)

        chip_specs = [("SQL", C_LORA), ("Code", C_RANK), ("Legal", C_A)]
        chips = VGroup()
        for name, col in chip_specs:
            r = RoundedRectangle(corner_radius=0.1, width=2.3, height=0.72,
                                 stroke_color=col, stroke_width=2.5, fill_color=col, fill_opacity=0.2)
            t = text(f"{name}  (35 MB)", 20, S.WHITE).move_to(r)
            chips.add(VGroup(r, t))
        chips.arrange(DOWN, buff=0.35).move_to(RIGHT * 3.2 + UP * 0.2)

        slot = RoundedRectangle(
            corner_radius=0.1, width=2.45, height=0.84,
            stroke_color=S.GREY, stroke_width=2, fill_opacity=0.0,
        ).next_to(shared, RIGHT, buff=0.45)
        swap_eq = MathTex(r"W_0 - B_1 A_1 + B_2 A_2", color=S.GREY).scale(0.85)
        swap_eq.to_edge(DOWN, buff=S.EDGE_BUFF + 0.1)

        with self.narrate(n[3]):
            self.play(
                FadeOut(VGroup(merged_grp, d["x"], d["h"], arr_x_m, arr_m_h,
                               deploy_tag, merge_eq, zero_badge)),
                run_time=0.6,
            )
            self.play(FadeIn(shared_grp), FadeIn(chips), Create(slot), FadeIn(swap_eq), run_time=1.0)
            # Swap chip 0 in, then swap chip 0 out and chip 1 in
            c0_home = chips[0].get_center().copy()
            self.play(chips[0].animate.move_to(slot), shared.animate.set_stroke(C_LORA), run_time=0.9)
            self.play(
                chips[0].animate.move_to(c0_home),
                chips[1].animate.move_to(slot),
                shared.animate.set_stroke(C_RANK),
                run_time=1.1,
            )
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S7_WhyItWorks(ExplainerScene):
    def construct(self):
        n = NARRATION["S7_WhyItWorks"]

        obj = text(
            "“How can a rank-4 nudge match\nchanging all 175 billion weights?”",
            S.HEADING_SIZE - 2, S.WHITE, line_spacing=1.2,
        )
        with self.narrate(n[0]):
            self.play(FadeIn(obj, shift=UP * 0.3), run_time=1.2)

        # Bar chart of directions inside W_0
        base_heights = [2.6, 2.25, 1.85, 0.55, 0.35, 0.22, 0.42, 0.18, 0.30, 0.25]
        boost_idx = (5, 7)  # quiet task-specific directions amplified ~20× (visually dramatic)
        bars = VGroup()
        for i, h in enumerate(base_heights):
            col = C_W0 if i < 3 else S.GREY
            op = 0.85 if i < 3 else 0.45
            b = Rectangle(width=0.52, height=h, fill_color=col, fill_opacity=op, stroke_width=0)
            bars.add(b)
        bars.arrange(RIGHT, buff=0.35, aligned_edge=DOWN).move_to(DOWN * 0.4)
        baseline = Line(bars.get_corner(DL) + LEFT * 0.4, bars.get_corner(DR) + RIGHT * 0.4,
                        color=S.GREY, stroke_width=2)

        gen_brace = Brace(VGroup(*bars[:3]), DOWN, color=C_W0, buff=0.15)
        gen_lab = text("loud general directions", 20, C_W0).next_to(gen_brace, DOWN, buff=0.15)
        quiet_brace = Brace(VGroup(*bars[3:]), DOWN, color=S.GREY, buff=0.15)
        quiet_lab = text("quiet specialized directions inside W₀", 20, S.GREY).next_to(quiet_brace, DOWN, buff=0.15)

        with self.narrate(n[1]):
            self.play(obj.animate.scale(0.62).to_edge(UP, buff=S.EDGE_BUFF), run_time=0.9)
            self.play(Create(baseline),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.06),
                      run_time=1.4)
            self.play(FadeIn(gen_brace, gen_lab, quiet_brace, quiet_lab), run_time=0.9)

        # ΔW amplifies a handful of quiet directions ~20×
        boost_arrows = VGroup()
        targets = []
        for idx, new_h in zip(boost_idx, (2.45, 2.25)):
            bar = bars[idx]
            tgt = resize_bar(bar, new_h).set_fill(C_RANK, opacity=0.95)
            targets.append((bar, tgt))
            arr = Arrow(bar.get_top() + UP * 0.08, tgt.get_top() + UP * 0.15, buff=0,
                        color=C_LORA, stroke_width=5, max_tip_length_to_length_ratio=0.22)
            boost_arrows.add(arr)

        amp_tag = VGroup(
            text("~20× amplification", S.BODY_SIZE - 2, C_RANK, weight="BOLD"),
            text("of quiet task directions  (r = 4, Hu et al. §7.3)", 19, S.GREY),
        ).arrange(DOWN, buff=0.12).move_to(RIGHT * 2.2 + UP * 1.45)

        with self.narrate(n[2]):
            self.play(*[b.animate.set_fill(C_RANK, opacity=0.95) for b, _ in targets], run_time=0.6)
            self.play(
                *[Transform(b, tgt) for b, tgt in targets],
                *[GrowArrow(a) for a in boost_arrows],
                FadeIn(amp_tag, shift=DOWN * 0.15),
                run_time=1.8,
            )

        takeaway = text("Fine-tuning isn't rebuilding the brain — it's turning up the right dials.",
                        S.BODY_SIZE - 4, C_LORA)
        takeaway.to_edge(DOWN, buff=S.EDGE_BUFF)
        with self.narrate(n[3]):
            self.play(FadeOut(boost_arrows), FadeIn(takeaway, shift=UP * 0.2), run_time=1.0)
            self.play(Indicate(bars[5], color=C_LORA), Indicate(bars[7], color=C_LORA), run_time=1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S8_InPractice(ExplainerScene):
    def construct(self):
        n = NARRATION["S8_InPractice"]
        head = text("Where to attach LoRA — and its limits", S.HEADING_SIZE - 2, S.WHITE)
        head.to_edge(UP, buff=S.EDGE_BUFF)

        # Transformer block diagram in upper band
        proj_names = ["W_q", "W_k", "W_v", "W_o"]
        projs = VGroup()
        for p in proj_names:
            r = RoundedRectangle(corner_radius=0.1, width=1.15, height=0.95,
                                 stroke_color=C_W0, stroke_width=2.5, fill_color=C_W0, fill_opacity=0.2)
            t = MathTex(p, color=S.WHITE).scale(0.95).move_to(r)
            projs.add(VGroup(r, t))
        projs.arrange(RIGHT, buff=0.3)

        attn_box = RoundedRectangle(
            corner_radius=0.15, width=projs.width + 0.6, height=1.75,
            stroke_color=S.DIM, stroke_width=2, fill_opacity=0.0,
        )
        attn_lab = text("Self-Attention", 20, S.GREY).next_to(attn_box, UP, buff=0.12)
        projs.move_to(attn_box)
        attn_grp = VGroup(attn_box, attn_lab, projs)

        mlp_box = RoundedRectangle(
            corner_radius=0.15, width=2.4, height=1.75,
            stroke_color=C_W0, stroke_width=2.5, fill_color=C_W0, fill_opacity=0.2,
        )
        mlp_lab = text("MLP / FFN", 24, S.WHITE).move_to(mlp_box)
        mlp_grp = VGroup(mlp_box, mlp_lab)

        arch = VGroup(attn_grp, mlp_grp).arrange(RIGHT, buff=1.1, aligned_edge=DOWN)
        arch.move_to(UP * 1.1)
        conn = Arrow(attn_box.get_right(), mlp_box.get_left(), buff=0.1, color=S.GREY, stroke_width=3)

        def lora_pill(target_mob, col=C_LORA):
            pill = VGroup(
                RoundedRectangle(corner_radius=0.08, width=0.85, height=0.34,
                                 stroke_color=col, stroke_width=2, fill_color=S.BG, fill_opacity=0.95),
                text("LoRA", 15, col, weight="BOLD"),
            )
            return pill.next_to(target_mob, DOWN, buff=0.12)

        pill_q = lora_pill(projs[0], C_LORA)
        pill_v = lora_pill(projs[2], C_LORA)
        orig_note = VGroup(
            text("Original paper (2021):", 21, C_LORA),
            MathTex("W_q", color=C_LORA).scale(0.8),
            text("and", 21, C_LORA),
            MathTex("W_v", color=C_LORA).scale(0.8),
            text(",   r = 4 or 8", 21, C_LORA),
        ).arrange(RIGHT, buff=0.12).next_to(arch, DOWN, buff=0.78)

        with self.narrate(n[0]):
            self.play(FadeIn(head), FadeIn(arch), Create(conn), run_time=1.1)
            self.play(
                projs[0][0].animate.set_stroke(C_LORA, width=4),
                projs[2][0].animate.set_stroke(C_LORA, width=4),
                FadeIn(pill_q, shift=UP * 0.15),
                FadeIn(pill_v, shift=UP * 0.15),
                FadeIn(orig_note),
                run_time=1.3,
            )

        pill_k = lora_pill(projs[1], C_RANK)
        pill_o = lora_pill(projs[3], C_RANK)
        pill_m = lora_pill(mlp_box, C_RANK)
        later_note = text("Modern practice: often all linear layers (attention + MLP)", 21, C_RANK)
        later_note.move_to(orig_note)

        with self.narrate(n[1]):
            self.play(
                projs[1][0].animate.set_stroke(C_RANK, width=3.5),
                projs[3][0].animate.set_stroke(C_RANK, width=3.5),
                mlp_box.animate.set_stroke(C_RANK, width=3.5),
                FadeIn(pill_k, pill_o, pill_m, shift=UP * 0.15),
                FadeTransform(orig_note, later_note),
                run_time=1.4,
            )

        # Two honest caveat cards along the bottom
        def caveat_card(title_s, body_s):
            t1 = text(title_s, 23, C_ADAPT, weight="BOLD")
            t2 = text(body_s, 19, S.WHITE, line_spacing=1.15)
            inner = VGroup(t1, t2).arrange(DOWN, buff=0.15)
            box = RoundedRectangle(
                corner_radius=0.14, width=5.9, height=1.55,
                stroke_color=C_ADAPT, stroke_width=2, fill_color=S.BG, fill_opacity=0.92,
            )
            inner.move_to(box)
            return VGroup(box, inner)

        cav1 = caveat_card(
            "Limit 1: Rank capacity",
            "Huge distribution shifts (e.g. a new language)\ncan outgrow a tiny rank r.",
        )
        cav2 = caveat_card(
            "Limit 2: Mixed-adapter batching",
            "Mixing tasks in one batch keeps B·A unmerged\n(small runtime overhead).",
        )
        cavs = VGroup(cav1, cav2).arrange(RIGHT, buff=0.5).to_edge(DOWN, buff=S.EDGE_BUFF + 0.1)

        with self.narrate(n[2]):
            self.play(FadeIn(cav1, shift=UP * 0.25), run_time=1.1)
        with self.narrate(n[3]):
            self.play(FadeIn(cav2, shift=UP * 0.25), run_time=1.1)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S9_Payoff(ExplainerScene):
    def construct(self):
        n = NARRATION["S9_Payoff"]

        c1 = stat_card("10,000×", "fewer trainable params", "350 GB → 35 MB  (GPT-3 175B)", C_LORA)
        c2 = stat_card("3× less", "training GPU memory", "1.2 TB → 350 GB", C_RANK)
        c3 = stat_card("0 ms", "extra inference latency", "merged into W₀  (Hu et al., 2021)", C_WIN)
        for card in (c1, c2, c3):
            card.scale_to_fit_width(4.15)
        cards = VGroup(c1, c2, c3).arrange(RIGHT, buff=0.35).move_to(ORIGIN)

        with self.narrate(n[0]):
            self.play(FadeIn(c1, shift=UP * 0.3), run_time=1.2)
        with self.narrate(n[1]):
            self.play(FadeIn(c2, shift=UP * 0.3), run_time=1.0)
            self.play(FadeIn(c3, shift=UP * 0.3), run_time=1.0)

        q = lora_question_card()
        with self.narrate(n[2]):
            self.play(FadeOut(cards), run_time=0.7)
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.0)

        # Final visual: frozen W_0 + skinny B, A merging into glowing W + tagline
        w0 = matrix_block(2.0, 2.0, C_W0, "W_0", label_scale=1.15).move_to(LEFT * 1.9 + DOWN * 0.35)
        plus = MathTex("+", color=S.WHITE).scale(1.2).move_to(LEFT * 0.4 + DOWN * 0.35)
        b_s = matrix_block(0.45, 2.0, C_B, "B", label_scale=0.9).move_to(RIGHT * 0.4 + DOWN * 0.35)
        a_s = matrix_block(2.0, 0.45, C_A, "A", label_scale=0.9).move_to(RIGHT * 2.0 + DOWN * 0.35)

        merged = RoundedRectangle(
            corner_radius=0.14, width=2.6, height=2.1,
            stroke_color=C_LORA, stroke_width=5, fill_color=C_W0, fill_opacity=0.35,
        ).move_to(DOWN * 0.35)
        merged_lab = MathTex(r"W_0 + BA", color=C_LORA).scale(0.92).move_to(merged)
        merged_grp = VGroup(merged, merged_lab)

        tagline = text("Freeze what it knows. Only learn the tiny nudge.", S.HEADING_SIZE - 4, S.WHITE)
        tagline.to_edge(DOWN, buff=S.EDGE_BUFF + 0.15)

        with self.narrate(n[3]):
            self.play(FadeIn(w0, plus, b_s, a_s), run_time=1.0)
            self.play(
                FadeOut(plus),
                ReplacementTransform(VGroup(w0, b_s, a_s), merged_grp),
                run_time=1.5,
            )
            self.play(Write(tagline), run_time=1.4)
        self.wait(1.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.2)
