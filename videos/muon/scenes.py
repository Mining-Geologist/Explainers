"""Muon explainer — all scenes.

Render one:   .venv/bin/manim -ql videos/muon/scenes.py S4_SVD
Render all:   .venv/bin/python videos/muon/build.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import (  # noqa: E402
    ExplainerScene, faint_plane, matrix_tex, question_card, resize_bar, rot,
    sigma_bars, stat_card, text, title_card, unit_circle,
)
from videos.muon.narration import NARRATION  # noqa: E402


# ── Shared numbers (one source of truth for every scene) ─────────────────
THETA_V, THETA_U = -25, 40
SIGMA = np.array([2.6, 0.12])
V = rot(THETA_V)
U = rot(THETA_U)
G = U @ np.diag(SIGMA) @ V.T
UVt = U @ V.T

UNIT = 1.15                         # scene units per unit length
CENTER = LEFT * 3.1 + DOWN * 0.35   # where the linear-algebra stage lives
BAR_SCALE = 0.8

NS_A, NS_B, NS_C = 3.4445, -4.7750, 2.0315


def phi(x):
    return NS_A * x + NS_B * x**3 + NS_C * x**5


def caption(s, color=S.GREY, size=S.CAPTION_SIZE):
    return text(s, size, color).to_edge(DOWN, buff=S.EDGE_BUFF)


def math(tex, color=S.WHITE, **kw):
    return MathTex(tex, color=color, **kw)


def vec3(v2):
    return np.array([v2[0], v2[1], 0.0])


def axis_segments(center=CENTER, unit=UNIT, colors=(S.PINK, S.PINK)):
    """Two radius segments along V's columns (the input directions), with end dots."""
    segs = VGroup()
    for i in range(2):
        end = center + unit * vec3(V[:, i])
        segs.add(VGroup(Line(center, end, color=colors[i], stroke_width=6),
                        Dot(end, color=colors[i], radius=0.06)))
    return segs


def svd_stage(matrix=None):
    """Circle + marker + V-axis segments, optionally already pushed through `matrix`."""
    circ = unit_circle(CENTER, UNIT)
    segs = axis_segments()
    g = VGroup(circ, segs)
    if matrix is not None:
        g.apply_matrix(matrix, about_point=CENTER)
    return g


def svd_equation():
    eq = MathTex("G", "=", "U", r"\Sigma", r"V^{\top}").scale(1.4)
    eq[0].set_color(S.RED)
    eq[2].set_color(S.PURPLE)
    eq[3].set_color(S.TEAL)
    eq[4].set_color(S.PINK)
    eq.move_to(RIGHT * 3.4 + UP * 2.3)
    return eq


def bars_at(values):
    b = sigma_bars(values, scale=BAR_SCALE)
    b.move_to(RIGHT * 3.4 + DOWN * 1.4, aligned_edge=DOWN)
    return b


# ═════════════════════════════════════════════════════════════════════════
class S1_Hook(ExplainerScene):
    def construct(self):
        n = NARRATION["S1_Hook"]
        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 4, 1], x_length=8.5, y_length=4,
                    tips=False, axis_config={"color": S.DIM, "include_ticks": False})
        axes.shift(DOWN * 1.0)
        f = lambda x: 0.33 * x**2 + 0.22 * np.sin(2.3 * x) + 0.35  # noqa: E731
        df = lambda x: 0.66 * x + 0.22 * 2.3 * np.cos(2.3 * x)    # noqa: E731
        curve = axes.plot(f, x_range=[-2.95, 2.95], color=S.BLUE, stroke_width=5)
        xlab = text("weights", S.CAPTION_SIZE, S.GREY).next_to(axes.x_axis, DOWN, buff=0.2)
        ylab = text("loss", S.CAPTION_SIZE, S.GREY).next_to(axes, LEFT, buff=0.2).shift(UP * 1.2)

        xs = [-2.6]
        for _ in range(6):
            xs.append(xs[-1] - 0.45 * df(xs[-1]))
        ball = Dot(axes.c2p(xs[0], f(xs[0])), radius=0.13, color=S.WHITE)

        with self.narrate(n[0]) as t:
            self.play(Create(axes), Create(curve), FadeIn(xlab, ylab), run_time=1.5)
            self.play(FadeIn(ball, scale=0.5), run_time=0.4)
            step_time = max((t.get_remaining_duration() - 0.3) / (len(xs) - 1), 0.4)
            for a, b in zip(xs, xs[1:]):
                p0, p1 = axes.c2p(a, f(a)), axes.c2p(b, f(b))
                arrow = Arrow(p0, p1, buff=0.12, color=S.RED, stroke_width=5,
                              max_tip_length_to_length_ratio=0.35)
                self.play(GrowArrow(arrow), run_time=step_time * 0.4)
                self.play(ball.animate.move_to(p1), FadeOut(arrow), run_time=step_time * 0.6)

        q = question_card("Given the gradient, what step do we take?")
        answers = VGroup(*[text(s, S.BODY_SIZE, S.GREY) for s in
                           ["Gradient descent", "Momentum", "Adam"]]).arrange(RIGHT, buff=0.9)
        answers.next_to(q, DOWN, buff=0.4)
        with self.narrate(n[1]) as t:
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(a, shift=UP * 0.2) for a in answers], lag_ratio=0.5),
                      run_time=min(2.5, t.get_remaining_duration()))

        muon = answers[-1].copy()
        title = title_card("Muon", "MomentUm Orthogonalized by Newton–Schulz")
        with self.narrate(n[2]):
            self.play(FadeOut(VGroup(axes, curve, xlab, ylab, ball)), run_time=0.8)
            self.play(answers.animate.set_opacity(0.35), run_time=0.4)
            self.play(FadeIn(title, shift=UP * 0.3), run_time=1.2)

        W = matrix_tex([[0.8, -1.3, 0.4], [2.1, 0.4, -0.7], [-0.5, 1.6, 0.9]], color=S.BLUE).scale(1.1)
        W.move_to(DOWN * 1.2)
        tag = text("not just a bag of numbers", S.BODY_SIZE, S.BLUE).next_to(W, DOWN, buff=0.35)
        with self.narrate(n[3]):
            self.play(FadeOut(q, answers), title.animate.scale(0.7).to_edge(UP, buff=0.8), run_time=1.0)
            self.play(Write(W), run_time=1.5)
            self.play(FadeIn(tag, shift=UP * 0.2), run_time=0.8)
        self.play(FadeOut(VGroup(title, W, tag, muon)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S2_MatrixIsTransform(ExplainerScene):
    def construct(self):
        n = NARRATION["S2_MatrixIsTransform"]
        Wm = np.array([[1.2, 0.7], [-0.3, 0.9]])
        W = Matrix(Wm, h_buff=2.2, v_buff=1.3, bracket_h_buff=0.75).set_color(S.BLUE).scale(1.2)
        etas = VGroup()
        # one step-size tag per entry, tucked as a superscript beside it
        for i, e in enumerate(W.get_entries()):
            etas.add(math(rf"\eta_{{{i // 2 + 1}{i % 2 + 1}}}", color=S.ORANGE).scale(0.6)
                     .next_to(e, UR, buff=0.08))
        cap = caption("Adam: a separate step size for every entry", S.ORANGE)

        with self.narrate(n[0]) as t:
            self.play(Write(W), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(e, scale=0.5) for e in etas], lag_ratio=0.3), run_time=1.6)
            self.play(FadeIn(cap), run_time=0.6)

        plane = faint_plane()
        label = VGroup(math("W", color=S.BLUE).scale(1.2), matrix_tex(Wm, color=S.BLUE).scale(0.8)).arrange(RIGHT, buff=0.2)
        box = BackgroundRectangle(label, fill_color=S.BG, fill_opacity=0.9, buff=0.2)
        corner = VGroup(box, label).to_corner(UL, buff=S.EDGE_BUFF)
        v = np.array([1.0, 1.0])
        vin = Arrow(ORIGIN, vec3(v), buff=0, color=S.YELLOW, stroke_width=6)
        vout = Arrow(ORIGIN, vec3(Wm @ v), buff=0, color=S.BLUE, stroke_width=6)
        lin = math(r"\vec v", color=S.YELLOW).next_to(vin.get_end(), UL, buff=0.1)
        lout = math(r"W\vec v", color=S.BLUE).next_to(vout.get_end(), RIGHT, buff=0.15)

        with self.narrate(n[1]):
            self.play(FadeOut(etas, cap), ReplacementTransform(W, label[1]), FadeIn(box, label[0]), run_time=1.2)
            self.add(corner)
            self.play(FadeIn(plane), run_time=0.8)
            self.bring_to_front(corner)
            self.play(GrowArrow(vin), FadeIn(lin), run_time=0.8)
            self.play(TransformFromCopy(vin, vout), FadeIn(lout), run_time=1.2)

        square = Square(side_length=1, fill_color=S.YELLOW, fill_opacity=0.25, stroke_color=S.YELLOW)
        square.move_to(RIGHT * 0.5 + UP * 0.5)
        with self.narrate(n[2]) as t:
            self.play(FadeOut(vout, lout, lin), FadeIn(square), run_time=0.7)
            self.play(ApplyMatrix(Wm, VGroup(plane, square, vin), about_point=ORIGIN),
                      run_time=max(3.0, t.get_remaining_duration() - 0.5))
        self.play(FadeOut(VGroup(plane, square, vin, corner)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S3_LopsidedUpdate(ExplainerScene):
    def construct(self):
        n = NARRATION["S3_LopsidedUpdate"]
        plane = faint_plane(CENTER, UNIT)
        head = VGroup(text("the update", S.HEADING_SIZE, S.WHITE), math("G", color=S.RED).scale(1.5))
        head.arrange(RIGHT, buff=0.25).move_to(RIGHT * 3.4 + UP * 2.5)
        Gtex = matrix_tex(G, color=S.RED, fmt="{:.2f}").next_to(head, DOWN, buff=0.4)

        with self.narrate(n[0]):
            self.play(FadeIn(plane), run_time=0.8)
            self.play(Write(head), run_time=1.0)
            self.play(FadeIn(Gtex, shift=UP * 0.2), run_time=0.8)

        circ = unit_circle(CENTER, UNIT)
        spokes = VGroup(*[
            Line(CENTER, CENTER + UNIT * vec3([np.cos(a), np.sin(a)]), color=S.WHITE,
                 stroke_width=2, stroke_opacity=0.6)
            for a in np.linspace(0, TAU, 12, endpoint=False)
        ])
        with self.narrate(n[1]):
            self.play(Create(circ[0]), FadeIn(circ[1]), run_time=1.5)
            self.play(LaggedStart(*[Create(s) for s in spokes], lag_ratio=0.08), run_time=1.2)

        stage = VGroup(circ, spokes)
        u1, u2 = vec3(U[:, 0]), vec3(U[:, 1])
        big = DoubleArrow(CENTER - UNIT * SIGMA[0] * u1, CENTER + UNIT * SIGMA[0] * u1, buff=0,
                          color=S.TEAL, stroke_width=3, tip_length=0.2)
        half = UNIT * SIGMA[1]  # true length of the short semi-axis
        small = VGroup(Line(CENTER - half * u2, CENTER + half * u2, color=S.TEAL, stroke_width=7),
                       Dot(CENTER + half * u2, radius=0.05, color=S.TEAL),
                       Dot(CENTER - half * u2, radius=0.05, color=S.TEAL))
        lbig = text("huge push", S.CAPTION_SIZE, S.TEAL).next_to(big.get_end(), UP, buff=0.15)
        lsmall = text("almost nothing", S.CAPTION_SIZE, S.TEAL).move_to(CENTER + 1.3 * u2 + LEFT * 0.4)
        pointer = Arrow(lsmall.get_bottom(), CENTER + half * u2, buff=0.1, color=S.TEAL,
                        stroke_width=3, max_tip_length_to_length_ratio=0.15)
        with self.narrate(n[2]):
            # colour first: two animations on the same mobject would fight
            self.play(circ[0].animate.set_color(S.RED), run_time=0.4)
            self.play(ApplyMatrix(G, stage, about_point=CENTER), run_time=2.5)
            self.play(GrowFromCenter(big), FadeIn(lbig), run_time=0.9)
            self.play(FadeIn(small), FadeIn(lsmall), GrowArrow(pointer), run_time=0.9)

        cap = caption("Momentum & Adam updates in transformers: almost low rank  (Jordan, 2024)")
        with self.narrate(n[3]):
            self.play(FadeIn(cap), run_time=0.8)
            self.play(Indicate(big, color=S.YELLOW), run_time=1.2)
        self.play(FadeOut(VGroup(spokes, big, small, lbig, lsmall, pointer, cap, Gtex, head)), run_time=0.8)
        self.wait(0.2)


# ═════════════════════════════════════════════════════════════════════════
class S4_SVD(ExplainerScene):
    def construct(self):
        n = NARRATION["S4_SVD"]
        plane = faint_plane(CENTER, UNIT)
        squashed = unit_circle(CENTER, UNIT).apply_matrix(G, about_point=CENTER)
        squashed[0].set_color(S.RED)
        self.add(plane, squashed)  # continuity: where S3 left off

        stage = svd_stage()
        eq = svd_equation()
        eq[2:].set_opacity(0.25)
        with self.narrate(n[0]):
            self.play(Transform(squashed, stage[0]), run_time=1.5)
            self.remove(squashed); self.add(stage[0])
            self.play(Create(stage[1]), run_time=0.8)
            self.play(Write(eq), run_time=1.2)

        def stage_step(matrix, part, beat):
            with self.narrate(beat) as t:
                self.play(eq[part].animate.set_opacity(1).scale(1.2), run_time=0.4)
                self.play(ApplyMatrix(matrix, stage, about_point=CENTER),
                          run_time=max(1.2, t.duration - 0.9))
                self.play(eq[part].animate.scale(1 / 1.2), run_time=0.3)

        stage_step(V.T, 4, n[1])                  # rotate
        stage_step(np.diag(SIGMA), 3, n[2])       # stretch
        stage_step(U, 2, n[3])                    # rotate again

        with self.narrate(n[4]):
            self.play(stage[0][0].animate.set_color(S.RED), run_time=0.6)
            self.play(Circumscribe(eq, color=S.YELLOW), run_time=1.5)

        bars = bars_at(SIGMA)
        with self.narrate(n[5]):
            self.play(Create(bars[0]), run_time=0.4)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars[1]], lag_ratio=0.4),
                      FadeIn(bars[2]), run_time=1.5)
            self.play(Indicate(bars[1][0], color=S.YELLOW), run_time=0.8)
            self.play(Indicate(bars[1][1], color=S.YELLOW, scale_factor=2.0), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S5_Orthogonalize(ExplainerScene):
    def construct(self):
        n = NARRATION["S5_Orthogonalize"]
        plane = faint_plane(CENTER, UNIT)
        stage = svd_stage(G)
        stage[0][0].set_color(S.RED)
        eq = svd_equation()
        bars = bars_at(SIGMA)
        self.add(plane, stage, eq, bars)  # continuity: where S4 left off

        qm = text("?", 96, S.YELLOW).next_to(bars, RIGHT, buff=0.6)
        with self.narrate(n[0]):
            self.play(FadeIn(qm, scale=0.5), run_time=0.6)
            self.wait(S.PONDER)

        with self.narrate(n[1]):
            self.play(FadeOut(qm), Indicate(stage[1], color=S.YELLOW), run_time=1.4)
            self.play(Indicate(eq[3], color=S.YELLOW, scale_factor=1.5),
                      Indicate(bars[1], color=S.RED), run_time=1.4)

        one_line = DashedLine(bars[0].get_left() + UP * BAR_SCALE, bars[0].get_right() + UP * BAR_SCALE,
                              color=S.YELLOW, stroke_width=2)
        one_lab = math("1", color=S.YELLOW).scale(0.8).next_to(one_line, RIGHT, buff=0.15)
        eq_I = MathTex("G", "=", "U", "I", r"V^{\top}").scale(1.4).move_to(eq)
        for i, c in [(0, S.RED), (2, S.PURPLE), (3, S.YELLOW), (4, S.PINK)]:
            eq_I[i].set_color(c)
        with self.narrate(n[2]):
            self.play(Create(one_line), FadeIn(one_lab), run_time=0.6)
            self.play(*[Transform(b, resize_bar(b, BAR_SCALE).set_color(S.YELLOW)) for b in bars[1]],
                      run_time=1.6)
            self.play(TransformMatchingTex(eq, eq_I), run_time=1.0)

        target = svd_stage(UVt)
        target[0][0].set_color(S.YELLOW)
        target[1].set_color(S.YELLOW)
        eq_O = MathTex("O", "=", "U", r"V^{\top}").scale(1.4).move_to(eq_I)
        eq_O[0].set_color(S.YELLOW); eq_O[2].set_color(S.PURPLE); eq_O[3].set_color(S.PINK)
        cap = text("every direction gets the same size push", S.BODY_SIZE - 2, S.YELLOW)
        cap.next_to(eq_O, DOWN, buff=0.4)
        with self.narrate(n[3]):
            self.play(Transform(stage, target), run_time=2.2)
            self.play(TransformMatchingTex(eq_I, eq_O), run_time=1.0)
            self.play(FadeIn(cap, shift=UP * 0.2), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S6_WhyPrincipled(ExplainerScene):
    def construct(self):
        n = NARRATION["S6_WhyPrincipled"]
        obj = text("“Isn't throwing away the magnitudes\nthrowing away information?”",
                   S.HEADING_SIZE, S.WHITE, line_spacing=1.2)
        with self.narrate(n[0]):
            self.play(FadeIn(obj, shift=UP * 0.3), run_time=1.2)

        R = 1.9
        c = LEFT * 3.6 + UP * 0.1
        cap_circle = DashedVMobject(Circle(radius=R, color=S.GREY, stroke_width=3), num_dashes=48).move_to(c)
        eta = math(r"\eta", color=S.GREY).next_to(cap_circle, RIGHT, buff=0.15)
        budget = text("budget: no input direction\nmoves more than η", S.CAPTION_SIZE, S.GREY, line_spacing=1.1)
        budget.next_to(cap_circle, DOWN, buff=0.3)
        raw = Circle(radius=R, color=S.RED, stroke_width=5).move_to(c)
        raw.apply_matrix(rot(THETA_U) @ np.diag([1, SIGMA[1] / SIGMA[0] * 3]) @ rot(-THETA_U), about_point=c)
        rawlab = text("raw gradient, scaled to fit", S.CAPTION_SIZE, S.RED)
        with self.narrate(n[1]):
            self.play(obj.animate.scale(0.6).to_edge(UP, buff=S.EDGE_BUFF), run_time=0.9)
            self.play(Create(cap_circle), FadeIn(eta), FadeIn(budget), run_time=1.4)
            rawlab.next_to(budget, DOWN, buff=0.2)
            self.play(Create(raw), FadeIn(rawlab), run_time=1.4)

        prob = math(r"\max_{\|\Delta W\|_{\mathrm{op}} \le \eta} \; \langle -G,\, \Delta W \rangle").scale(1.0)
        ans = MathTex(r"\Delta W", "=", r"-\eta\,", "U", r"V^{\top}").scale(1.2)
        ans[3].set_color(S.PURPLE); ans[4].set_color(S.PINK); ans[0].set_color(S.YELLOW)
        rhs = VGroup(prob, math(r"\Downarrow", color=S.GREY), ans).arrange(DOWN, buff=0.35)
        rhs.move_to(RIGHT * 3.3 + UP * 0.9)
        opnorm = text("spectral norm = the most any\ninput direction gets stretched",
                      S.CAPTION_SIZE, S.GREY, line_spacing=1.1).next_to(rhs, DOWN, buff=0.45)
        best = Circle(radius=R, color=S.YELLOW, stroke_width=6).move_to(c)
        with self.narrate(n[2]):
            self.play(Write(prob), FadeIn(opnorm), run_time=1.6)
            self.play(FadeIn(rhs[1]), Write(ans), run_time=1.4)
            self.play(Create(best), run_time=1.4)

        u2 = vec3(U[:, 1])
        short_end = c + u2 * R * SIGMA[1] / SIGMA[0] * 3
        boost = Arrow(short_end, c + u2 * R, buff=0, color=S.TEAL, stroke_width=6)
        vol = text("rare directions: volume up", S.CAPTION_SIZE, S.TEAL)
        vol.next_to(boost.get_end(), UP, buff=0.12).shift(RIGHT * 0.8)
        tag = text("= steepest descent for matrices", S.BODY_SIZE, S.YELLOW)
        tag.next_to(opnorm, DOWN, buff=0.45)
        with self.narrate(n[3]):
            self.play(FadeIn(tag, shift=UP * 0.2), run_time=1.0)
            self.play(GrowArrow(boost), FadeIn(vol), run_time=1.2)
            self.play(Indicate(best, color=S.YELLOW), run_time=1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S7_NewtonSchulz(ExplainerScene):
    def construct(self):
        n = NARRATION["S7_NewtonSchulz"]
        slow = VGroup(text("Full SVD — every matrix, every step", S.HEADING_SIZE, S.WHITE),
                      text("too slow", S.HEADING_SIZE, S.RED)).arrange(DOWN, buff=0.35)
        cross = Cross(slow[0], stroke_color=S.RED, stroke_width=5)
        with self.narrate(n[0]):
            self.play(FadeIn(slow[0]), run_time=1.0)
            self.play(Create(cross), FadeIn(slow[1]), run_time=1.0)

        it = MathTex(r"X \;\leftarrow\; aX \;+\; b\,(XX^{\top})X \;+\; c\,(XX^{\top})^2X").scale(1.1)
        sub = MathTex(r"U\Sigma V^{\top} \;\longmapsto\; U\,", r"(a\Sigma + b\Sigma^3 + c\Sigma^5)", r"\,V^{\top}")
        sub[1].set_color(S.TEAL)
        per = MathTex(r"\sigma \;\longmapsto\; a\sigma + b\sigma^3 + c\sigma^5", color=S.TEAL).scale(1.2)
        block = VGroup(it, sub, per).arrange(DOWN, buff=0.5)
        with self.narrate(n[1]):
            self.play(FadeOut(slow, cross), run_time=0.6)
            self.play(Write(it), run_time=1.6)
            self.play(FadeIn(sub, shift=DOWN * 0.2), run_time=1.2)
            self.play(TransformFromCopy(sub[1], per), run_time=1.2)

        axes = Axes(x_range=[0, 1.3, 0.5], y_range=[0, 1.4, 0.5], x_length=5.0, y_length=4.0,
                    tips=False, axis_config={"color": S.GREY, "include_numbers": True,
                                             "font_size": 22, "decimal_number_config": {"num_decimal_places": 1}})
        axes.move_to(LEFT * 3.4 + DOWN * 0.6)
        graph = axes.plot(phi, x_range=[0, 1.25], color=S.TEAL, stroke_width=5)
        one = DashedLine(axes.c2p(0, 1), axes.c2p(1.3, 1), color=S.YELLOW, stroke_width=2)
        coeffs = MathTex(r"\varphi(\sigma) = 3.4445\,\sigma - 4.7750\,\sigma^3 + 2.0315\,\sigma^5",
                         color=S.TEAL).scale(0.75)
        coeffs.next_to(axes, UP, buff=0.35)
        norm_note = text("first divide by ‖G‖, so every σ starts in [0, 1]", S.CAPTION_SIZE, S.GREY)
        norm_note.to_edge(DOWN, buff=S.EDGE_BUFF)

        nl = NumberLine(x_range=[0, 1.4, 0.1], length=5.6, color=S.GREY, include_numbers=False)
        nl.move_to(RIGHT * 3.3 + DOWN * 0.9)
        ticks = VGroup(*[math(f"{v:g}", color=S.GREY).scale(0.6).next_to(nl.n2p(v), DOWN, buff=0.2)
                         for v in (0, 0.5, 1)])
        band = Rectangle(width=nl.n2p(1.3)[0] - nl.n2p(0.68)[0], height=1.4, stroke_width=0,
                         fill_color=S.YELLOW, fill_opacity=0.15)
        band.move_to(nl.n2p(0.99) + UP * 0.35)
        band_lab = text("≈ 0.7 – 1.3", S.CAPTION_SIZE, S.YELLOW).next_to(band, UP, buff=0.12)
        vals = np.array([0.03, 0.08, 0.15, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0])
        dots = VGroup(*[Dot(nl.n2p(v) + UP * 0.25, radius=0.08, color=S.TEAL) for v in vals])
        counter = text("step 0", S.BODY_SIZE, S.WHITE).next_to(band_lab, UP, buff=0.3)
        sv_lab = text("singular values", S.CAPTION_SIZE, S.TEAL).next_to(nl, DOWN, buff=0.75)

        with self.narrate(n[2]):
            self.play(block.animate.scale(0.55).to_edge(UP, buff=0.3), FadeOut(it), run_time=1.0)
            self.play(FadeOut(block[2]), FadeOut(block[1]), Create(axes), FadeIn(coeffs), run_time=1.2)
            self.play(Create(graph), Create(one), run_time=1.6)
            self.play(FadeIn(norm_note), run_time=0.6)

        def step_to(k, beat, run=1.4):
            nonlocal vals
            vals = phi(vals)
            new_counter = text(f"step {k}", S.BODY_SIZE, S.WHITE).move_to(counter)
            anims = [d.animate.move_to(nl.n2p(v) + UP * 0.25) for d, v in zip(dots, vals)]
            if beat is None:
                self.play(*anims, Transform(counter, new_counter), run_time=run)
            else:
                with self.narrate(beat):
                    self.play(*anims, Transform(counter, new_counter), run_time=run)

        with self.narrate(n[3]):
            self.play(Create(nl), FadeIn(ticks), FadeIn(sv_lab), FadeIn(counter), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.0)
            self.play(FadeIn(band), FadeIn(band_lab), run_time=0.5)
            vals = phi(vals)
            self.play(*[d.animate.move_to(nl.n2p(v) + UP * 0.25) for d, v in zip(dots, vals)],
                      Transform(counter, text("step 1", S.BODY_SIZE, S.WHITE).move_to(counter)),
                      run_time=1.4)
        step_to(2, n[4], run=1.0)
        with self.narrate(n[5]):
            for k in (3, 4, 5):
                step_to(k, None, run=0.8)
            self.play(Indicate(band, color=S.YELLOW, scale_factor=1.05), run_time=0.8)

        gpu = text("only matrix multiplications  →  fast on GPUs", S.BODY_SIZE, S.GREEN)
        gpu.move_to(norm_note)
        with self.narrate(n[6]):
            self.play(Circumscribe(band, color=S.YELLOW), run_time=1.5)
            self.play(FadeOut(norm_note), FadeIn(gpu, shift=UP * 0.2), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S8_Algorithm(ExplainerScene):
    def construct(self):
        n = NARRATION["S8_Algorithm"]
        head = text("Muon", S.TITLE_SIZE, S.YELLOW).to_edge(UP, buff=S.EDGE_BUFF)

        def line(parts, colors, note):
            m = MathTex(*parts).scale(1.15)
            for i, c in colors.items():
                m[i].set_color(c)
            return VGroup(m, text(note, S.CAPTION_SIZE + 2, S.GREY))

        lines = [
            line(["B", r"\;\leftarrow\;", r"\mu", "B", "+", "G"], {0: S.RED, 3: S.RED, 5: S.RED}, "momentum"),
            line(["O", r"\;\leftarrow\;", r"\mathrm{NewtonSchulz}_5", "(B)"], {0: S.YELLOW, 2: S.TEAL, 3: S.RED},
                 "orthogonalize"),
            line(["W", r"\;\leftarrow\;", "W", r"-\,\eta\,", "O"], {0: S.BLUE, 2: S.BLUE, 4: S.YELLOW}, "step"),
        ]
        maths = VGroup(*[l[0] for l in lines]).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        maths.move_to(UP * 0.9 + LEFT * 0.8)
        for l in lines:
            l[1].next_to(maths, RIGHT, buff=0.9).match_y(l[0])

        with self.narrate(n[0]):
            self.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.8)
        for l, beat in zip(lines, n[1:4]):
            with self.narrate(beat):
                self.play(Write(l[0]), FadeIn(l[1]), run_time=1.2)

        boxes = VGroup()
        for name, opt, col in [("Embedding", "AdamW", S.GREY), ("Hidden\nmatrices", "Muon", S.YELLOW),
                               ("Output\nhead", "AdamW", S.GREY), ("Norms &\nbiases", "AdamW", S.GREY)]:
            r = RoundedRectangle(corner_radius=0.15, width=2.4, height=1.1, stroke_color=col, stroke_width=3)
            t = text(name, S.CAPTION_SIZE, S.WHITE, line_spacing=1.0).move_to(r)
            o = text(opt, S.CAPTION_SIZE, col).next_to(r, DOWN, buff=0.18)
            boxes.add(VGroup(r, t, o))
        boxes.arrange(RIGHT, buff=0.45).to_edge(DOWN, buff=0.7)
        with self.narrate(n[4]):
            self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in boxes], lag_ratio=0.25), run_time=1.8)
            self.play(Indicate(boxes[1], color=S.YELLOW), run_time=1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S9_Payoff(ExplainerScene):
    def construct(self):
        n = NARRATION["S9_Payoff"]
        c1 = stat_card("1.35×", "faster NanoGPT speedrun", "Keller Jordan, Dec 2024")
        c2 = stat_card("~2×", "compute efficiency vs AdamW", "Moonshot AI, “Muon is Scalable”, 2025")
        VGroup(c1, c2).arrange(RIGHT, buff=0.6).move_to(ORIGIN)
        with self.narrate(n[0]):
            self.play(FadeIn(c1, shift=UP * 0.3), run_time=1.0)
        with self.narrate(n[1]):
            self.play(FadeIn(c2, shift=UP * 0.3), run_time=1.0)

        q = question_card("Given the gradient, what step do we take?")
        with self.narrate(n[2]):
            self.play(FadeOut(c1, c2), run_time=0.7)
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.0)

        c = DOWN * 0.5
        ell = unit_circle(c, 1.5).apply_matrix(rot(THETA_U) @ np.diag([1.5, 0.15]) @ rot(-THETA_U), about_point=c)
        ell[0].set_color(S.RED)
        circ = unit_circle(c, 1.5).apply_matrix(rot(THETA_U), about_point=c)
        circ.set_color(S.YELLOW)
        tagline = text("Trust the direction, not the loudness.", S.HEADING_SIZE, S.WHITE)
        tagline.to_edge(DOWN, buff=S.EDGE_BUFF + 0.2)
        with self.narrate(n[3]):
            self.play(Create(ell), run_time=1.0)
            self.play(Transform(ell, circ), run_time=1.6)
            self.play(Write(tagline), run_time=1.4)
        self.wait(1.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.2)
