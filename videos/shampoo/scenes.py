"""Shampoo explainer: all scenes.

Render one:   .venv/bin/manim -ql --media_dir media/shampoo videos/shampoo/scenes.py S2_Ravine
Render all:   .venv/bin/python -m explainer.build shampoo
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from manim import *  # noqa: E402,F403

from explainer import style as S  # noqa: E402
from explainer.components import (  # noqa: E402
    ExplainerScene, question_card, rot, stat_card, text, unit_circle,
)
from videos.shampoo.narration import NARRATION  # noqa: E402


# ── Colour ledger (see script.md) ────────────────────────────────────────
C_LOSS = S.BLUE      # contours
C_GRAD = S.RED       # gradient, gradient descent path
C_ADAM = S.ORANGE    # diagonal / Adam
C_GOOD = S.YELLOW    # preconditioned step / result
C_L = S.PURPLE       # left (row) preconditioner L
C_R = S.PINK         # right (column) preconditioner R


# ── The ravine: one source of truth for every scene ─────────────────────
TILT = 35
H = rot(TILT) @ np.diag([1.0, 12.0]) @ rot(TILT).T
H_HALF = rot(TILT) @ np.diag([1.0, np.sqrt(12.0)]) @ rot(TILT).T
H_MHALF = np.linalg.inv(H_HALF)
K = 0.95                     # scene units per math unit
C = DOWN * 0.35              # minimum of the loss on screen
LEVELS = [0.7, 1.4, 2.1, 2.8, 3.5]   # long semi-axes of the contours
U_LONG = np.array([np.cos(np.deg2rad(TILT)), np.sin(np.deg2rad(TILT))])
U_PERP = np.array([-U_LONG[1], U_LONG[0]])
X0 = -3.2 * U_LONG + 0.3 * U_PERP


def P(x):
    """Math coordinates → scene point."""
    return C + K * np.array([x[0], x[1], 0.0])


def contours():
    g = VGroup()
    for i, a in enumerate(LEVELS):
        e = Circle(radius=K * a, stroke_width=3, color=C_LOSS,
                   stroke_opacity=1.0 - 0.13 * i).move_to(C)
        e.apply_matrix(H_MHALF, about_point=C)
        g.add(e)
    return g


def descent(Pm, lr, steps):
    xs = [X0.copy()]
    for _ in range(steps):
        xs.append(xs[-1] - lr * Pm @ (H @ xs[-1]))
    return xs


GD_PATH = descent(np.eye(2), 0.155, 14)
D_DIAG = np.diag(1 / np.diag(H))
# Same stability margin as gradient descent (lr ≈ 1.86 / largest eigenvalue), for a fair comparison.
DIAG_PATH = descent(D_DIAG, 1.86 / max(np.linalg.eigvals(D_DIAG @ H).real), 14)


def path_mob(xs, color, width=4):
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners([P(x) for x in xs])


def ball(x=X0):
    return Dot(P(x), radius=0.11, color=S.WHITE).set_z_index(5)


def caption(s, color=S.GREY, size=S.CAPTION_SIZE):
    return text(s, size, color).to_edge(DOWN, buff=S.EDGE_BUFF)


def grad_arrow(x=X0, length=1.3, color=C_GRAD):
    g = -(H @ x)
    g = g / np.linalg.norm(g) * length
    return Arrow(P(x), P(x) + np.array([g[0], g[1], 0]), buff=0, color=color,
                 stroke_width=6, max_tip_length_to_length_ratio=0.25).set_z_index(4)


def cell_grid(values, size=0.42, pos_color=C_GRAD, neg_color=S.BLUE, vmax=None):
    """Heat-map of a matrix: opacity = |value|, colour = sign."""
    vmax = vmax or np.abs(values).max()
    g = VGroup()
    rows, cols = values.shape
    for i in range(rows):
        for j in range(cols):
            v = values[i, j]
            sq = Square(side_length=size, stroke_width=1, stroke_color=S.DIM,
                        fill_color=pos_color if v >= 0 else neg_color,
                        fill_opacity=min(abs(v) / vmax, 1.0) * 0.95)
            sq.move_to(RIGHT * j * size + DOWN * i * size)
            g.add(sq)
    g.rows, g.cols = rows, cols
    return g


def refill(grid, values, vmax=None, pos_color=C_GRAD, neg_color=S.BLUE):
    vmax = vmax or np.abs(values).max()
    t = grid.copy()
    for sq, v in zip(t, values.flatten()):
        sq.set_fill(pos_color if v >= 0 else neg_color, opacity=min(abs(v) / vmax, 1.0) * 0.95)
    return t


def mpow(A, p):
    w, Q = np.linalg.eigh(A)
    return Q @ np.diag(np.maximum(w, 1e-12) ** p) @ Q.T


# A gradient with strongly unequal row and column scales, plus its history.
_rng = np.random.default_rng(3)
ROW_SCALE = np.array([2.6, 1.0, 0.45, 0.18])
COL_SCALE = np.array([1.8, 0.5, 1.2, 0.25, 0.9, 0.35])
HIST = [np.diag(ROW_SCALE) @ _rng.normal(size=(4, 6)) @ np.diag(COL_SCALE) for _ in range(30)]
G_NOW = HIST[-1]
L_ACC = sum(g @ g.T for g in HIST) + 1e-3 * np.eye(4)
R_ACC = sum(g.T @ g for g in HIST) + 1e-3 * np.eye(6)
G_LEFT = mpow(L_ACC, -0.25) @ G_NOW
G_BOTH = G_LEFT @ mpow(R_ACC, -0.25)


# ═════════════════════════════════════════════════════════════════════════
class S1_Hook(ExplainerScene):
    def construct(self):
        n = NARRATION["S1_Hook"]
        q = question_card("Given the gradient, what step do we take?")
        with self.narrate(n[0]):
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.2)

        cont = contours()
        b = ball()
        arr = grad_arrow()
        lab = text("downhill", S.CAPTION_SIZE, C_GRAD).next_to(arr.get_end(), RIGHT, buff=0.12)
        with self.narrate(n[1]):
            self.play(LaggedStart(*[Create(c) for c in cont], lag_ratio=0.15), run_time=2.0)
            self.play(FadeIn(b, scale=0.5), run_time=0.5)
            self.play(GrowArrow(arr), FadeIn(lab), run_time=1.0)

        bottom = Dot(C, radius=0.08, color=C_GOOD)
        toward = DashedLine(P(X0), C, color=C_GOOD, stroke_width=3)
        blab = text("the bottom", S.CAPTION_SIZE, C_GOOD).next_to(bottom, DR, buff=0.15)
        cap = caption("downhill  ≠  towards the bottom", S.WHITE, S.BODY_SIZE)
        with self.narrate(n[2]):
            self.play(FadeIn(bottom), Create(toward), FadeIn(blab), run_time=1.4)
            self.play(Indicate(arr, color=C_GRAD), run_time=0.8)
            self.play(FadeIn(cap, shift=UP * 0.2), run_time=0.8)
        self.play(FadeOut(VGroup(q, arr, lab, toward, blab, cap, bottom)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S2_Ravine(ExplainerScene):
    def construct(self):
        n = NARRATION["S2_Ravine"]
        cont = contours()
        b = ball()
        self.add(cont, b)  # continuity with S1

        center = Dot(C, radius=0.08, color=C_GOOD)
        same = text("same loss", S.CAPTION_SIZE, C_LOSS)
        same.next_to(cont[-1].point_from_proportion(0.15), UR, buff=0.1)
        with self.narrate(n[0]):
            self.play(Indicate(cont[-1], color=S.WHITE, scale_factor=1.03), FadeIn(same), run_time=1.4)
            self.play(FadeIn(center, scale=0.5), run_time=0.6)

        # tangent to the contour through X0, and the gradient perpendicular to it
        g = H @ X0
        tdir = np.array([-g[1], g[0]]) / np.linalg.norm(g)
        tangent = DashedLine(P(X0 - 0.9 * tdir), P(X0 + 0.9 * tdir), color=S.GREY, stroke_width=2)
        arr = grad_arrow()
        ra = RightAngle(Line(P(X0), P(X0 + tdir)), Line(P(X0), arr.get_end()), length=0.18,
                        color=S.GREY, quadrant=(1, 1))
        wall = text("straight into the wall", S.CAPTION_SIZE, C_GRAD).next_to(arr.get_end(), RIGHT, buff=0.12)
        with self.narrate(n[1]):
            self.play(Create(tangent), run_time=0.8)
            self.play(GrowArrow(arr), Create(ra), run_time=1.0)
            self.play(FadeIn(wall), run_time=0.6)

        path = path_mob(GD_PATH, C_GRAD)
        lab = text("gradient descent", S.BODY_SIZE, C_GRAD).to_corner(UR, buff=S.EDGE_BUFF)
        with self.narrate(n[2]) as t:
            self.play(FadeOut(tangent, ra, wall, arr, same), FadeIn(lab), run_time=0.6)
            per = max((t.get_remaining_duration() - 0.5) / (len(GD_PATH) - 1), 0.25)
            for k in range(1, len(GD_PATH)):
                seg = Line(P(GD_PATH[k - 1]), P(GD_PATH[k]), color=C_GRAD, stroke_width=4)
                self.play(Create(seg), b.animate.move_to(P(GD_PATH[k])), run_time=per)
        self.wait(0.4)


# ═════════════════════════════════════════════════════════════════════════
class S3_Precondition(ExplainerScene):
    def construct(self):
        n = NARRATION["S3_Precondition"]
        cont = contours()
        b = ball()
        center = Dot(C, radius=0.08, color=C_GOOD)
        zig = path_mob(GD_PATH, C_GRAD).set_stroke(opacity=0.35)
        self.add(cont, zig, center, b)

        lab = text("reshaped space", S.BODY_SIZE, C_GOOD).to_corner(UR, buff=S.EDGE_BUFF)
        # The ball is a point: move it to its new position rather than deforming it.
        def warp(m):
            return P(m @ X0)
        with self.narrate(n[0]):
            self.play(FadeOut(zig), run_time=0.5)
            self.play(ApplyMatrix(H_HALF, cont, about_point=C), b.animate.move_to(warp(H_HALF)),
                      FadeIn(lab), run_time=2.5)

        bowl_arrow = Arrow(b.get_center(), C, buff=0.1, color=C_GOOD, stroke_width=6)
        with self.narrate(n[1]):
            self.play(GrowArrow(bowl_arrow), run_time=1.0)
            self.play(Indicate(center, color=C_GOOD, scale_factor=2), run_time=0.8)

        straight = DashedLine(P(X0), C, color=C_GOOD, stroke_width=5)
        zig_again = path_mob(GD_PATH, C_GRAD).set_stroke(opacity=0.35)
        lab2 = text("original space", S.BODY_SIZE, S.WHITE).to_corner(UR, buff=S.EDGE_BUFF)
        with self.narrate(n[2]):
            self.play(FadeOut(bowl_arrow), run_time=0.4)
            self.play(ApplyMatrix(H_MHALF, cont, about_point=C), b.animate.move_to(P(X0)),
                      FadeTransform(lab, lab2), run_time=2.2)
            self.play(FadeIn(zig_again), run_time=0.5)
            self.play(Create(straight), run_time=1.2)
            self.play(b.animate.move_to(C), run_time=1.0)

        eq = MathTex(r"\Delta w", "=", r"-\eta", "P", r"\nabla L").scale(1.2)
        eq[3].set_color(C_GOOD); eq[4].set_color(C_GRAD)
        eq.to_corner(UL, buff=S.EDGE_BUFF)
        brace_lab = text("preconditioner, from the curvature", S.CAPTION_SIZE, C_GOOD)
        brace_lab.next_to(eq, DOWN, buff=0.25, aligned_edge=LEFT)
        with self.narrate(n[3]):
            self.play(Write(eq), run_time=1.4)
            self.play(Indicate(eq[3], color=C_GOOD, scale_factor=1.4), FadeIn(brace_lab), run_time=1.2)
        self.play(FadeOut(VGroup(eq, brace_lab, lab2, straight, zig_again)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S4_AdamDiagonal(ExplainerScene):
    def construct(self):
        n = NARRATION["S4_AdamDiagonal"]
        cont = contours()
        b = ball()
        center = Dot(C, radius=0.08, color=C_GOOD)
        self.add(cont, center, b)

        grid = NumberPlane(x_range=[-8, 8, 1], y_range=[-5, 5, 1],
                           background_line_style={"stroke_color": S.DIM, "stroke_width": 1,
                                                  "stroke_opacity": 0.6},
                           axis_config={"stroke_color": S.GREY, "stroke_width": 1}).move_to(C)
        grid.audit_skip = True
        diag_m = MathTex(r"\begin{bmatrix} \ast & 0 \\ 0 & \ast \end{bmatrix}", color=C_ADAM).scale(1.1)
        adam = VGroup(text("Adam", S.BODY_SIZE, C_ADAM), diag_m).arrange(DOWN, buff=0.25)
        adam.to_corner(UR, buff=S.EDGE_BUFF)
        stretch = np.diag([1.0, 1.7])
        with self.narrate(n[0]):
            self.play(FadeIn(grid), FadeIn(adam), run_time=1.0)
            self.bring_to_front(cont, center, b)
            self.play(ApplyMatrix(stretch, VGroup(grid, cont, b), about_point=C), run_time=1.6)
            self.play(ApplyMatrix(np.linalg.inv(stretch), VGroup(grid, cont, b), about_point=C), run_time=1.2)

        tilt = DashedLine(P(-3.8 * U_LONG), P(3.8 * U_LONG), color=S.GREY, stroke_width=2)
        tlab = text("tilted", S.CAPTION_SIZE, S.GREY).next_to(tilt.get_end(), UP, buff=0.1)
        dpath = path_mob(DIAG_PATH, C_ADAM)
        with self.narrate(n[1]) as t:
            self.play(FadeOut(grid), Create(tilt), FadeIn(tlab), run_time=1.0)
            per = max((t.get_remaining_duration() - 0.3) / (len(DIAG_PATH) - 1), 0.2)
            for k in range(1, len(DIAG_PATH)):
                seg = Line(P(DIAG_PATH[k - 1]), P(DIAG_PATH[k]), color=C_ADAM, stroke_width=4)
                self.play(Create(seg), b.animate.move_to(P(DIAG_PATH[k])), run_time=per)

        full_m = MathTex(r"\begin{bmatrix} \ast & \ast \\ \ast & \ast \end{bmatrix}", color=C_GOOD).scale(1.1)
        full = VGroup(text("needed", S.BODY_SIZE, C_GOOD), full_m).arrange(DOWN, buff=0.25)
        full.next_to(adam, DOWN, buff=0.6)
        with self.narrate(n[2]):
            self.play(FadeIn(full, shift=DOWN * 0.2), run_time=1.0)
            self.play(Indicate(full_m, color=C_GOOD), run_time=1.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S5_TooBig(ExplainerScene):
    def construct(self):
        n = NARRATION["S5_TooBig"]
        head = text("Full preconditioner: one entry per pair of parameters", S.BODY_SIZE, S.WHITE)
        head.to_edge(UP, buff=S.EDGE_BUFF)
        with self.narrate(n[0]):
            self.play(FadeIn(head), run_time=1.0)

        W = Square(side_length=1.2, fill_color=S.BLUE, fill_opacity=0.5, stroke_color=S.BLUE)
        W.move_to(LEFT * 4 + DOWN * 0.3)
        wlab = VGroup(text("one layer", S.CAPTION_SIZE, S.BLUE),
                      MathTex(r"1000 \times 1000 = 10^{6}", color=S.BLUE).scale(0.75)).arrange(DOWN, buff=0.12)
        wlab.next_to(W, DOWN, buff=0.25)
        with self.narrate(n[1]):
            self.play(DrawBorderThenFill(W), run_time=1.0)
            self.play(FadeIn(wlab), run_time=0.8)

        # The preconditioner is 10^6 x 10^6: 1000x wider than W. It can't fit; show it growing off-screen.
        big = Square(side_length=1.2, fill_color=C_GRAD, fill_opacity=0.25, stroke_color=C_GRAD)
        big.move_to(W.get_corner(UL), aligned_edge=UL)
        big.audit_skip = True  # deliberately grows past the frame
        blab = VGroup(MathTex(r"10^{6} \times 10^{6} = 10^{12}", color=C_GRAD).scale(1.0),
                      text("≈ 4 terabytes, for one layer", S.CAPTION_SIZE, C_GRAD)).arrange(DOWN, buff=0.15)
        blab.move_to(RIGHT * 2.6 + DOWN * 0.3)
        bg = BackgroundRectangle(blab, fill_color=S.BG, fill_opacity=0.85, buff=0.2)
        with self.narrate(n[2]):
            self.play(big.animate.scale(30, about_point=W.get_corner(UL)), run_time=2.5)
            self.bring_to_front(W)
            self.play(FadeIn(bg), FadeIn(blab), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S6_TwoSmall(ExplainerScene):
    def construct(self):
        n = NARRATION["S6_TwoSmall"]
        G = cell_grid(G_NOW).move_to(ORIGIN + UP * 0.3)
        glab = MathTex("G", color=C_GRAD).scale(1.3).next_to(G, UP, buff=0.3)
        row = SurroundingRectangle(VGroup(*G[0:6]), color=C_L, buff=0.03, stroke_width=4)
        col = SurroundingRectangle(VGroup(*[G[i * 6 + 2] for i in range(4)]), color=C_R, buff=0.03,
                                   stroke_width=4)
        rl = text("rows", S.CAPTION_SIZE, C_L).next_to(row, LEFT, buff=0.2)
        cl = text("columns", S.CAPTION_SIZE, C_R).next_to(col, DOWN, buff=0.2)
        with self.narrate(n[0]):
            self.play(LaggedStart(*[FadeIn(c) for c in G], lag_ratio=0.02), Write(glab), run_time=1.5)
            self.play(Create(row), FadeIn(rl), run_time=0.8)
            self.play(Create(col), FadeIn(cl), run_time=0.8)

        group = VGroup(G, glab, row, col, rl, cl)
        Lsq = cell_grid(L_ACC, size=0.42, pos_color=C_L, neg_color=S.BLUE)
        Rsq = cell_grid(R_ACC, size=0.42, pos_color=C_R, neg_color=S.BLUE)
        Leq = MathTex("L", r"\mathrel{+}=", "G", "G^{\\top}").scale(1.0)
        Leq[0].set_color(C_L); Leq[2].set_color(C_GRAD); Leq[3].set_color(C_GRAD)
        Req = MathTex("R", r"\mathrel{+}=", "G^{\\top}", "G").scale(1.0)
        Req[0].set_color(C_R); Req[2].set_color(C_GRAD); Req[3].set_color(C_GRAD)
        Lblock = VGroup(Lsq, Leq).arrange(DOWN, buff=0.35)
        Rblock = VGroup(Rsq, Req).arrange(DOWN, buff=0.35)
        Lblock.move_to(LEFT * 4.6 + DOWN * 0.2)
        Rblock.move_to(RIGHT * 4.4 + DOWN * 0.2)
        Ldim = text("4 × 4  (rows × rows)", 20, C_L).next_to(Lblock, DOWN, buff=0.2)
        Rdim = text("6 × 6  (cols × cols)", 20, C_R).next_to(Rblock, DOWN, buff=0.2)
        with self.narrate(n[1]):
            self.play(group.animate.scale(0.85).move_to(UP * 0.3), run_time=0.6)
            self.play(Write(Leq), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c) for c in Lsq], lag_ratio=0.03), FadeIn(Ldim), run_time=1.2)
        with self.narrate(n[2]):
            self.play(Write(Req), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c) for c in Rsq], lag_ratio=0.02), FadeIn(Rdim), run_time=1.2)

        count = MathTex(r"10^{6} + 10^{6} = 2\times 10^{6}", r"\quad\text{vs}\quad", r"10^{12}").scale(0.9)
        count[0].set_color(C_GOOD); count[2].set_color(C_GRAD)
        count.to_edge(UP, buff=S.EDGE_BUFF)
        with self.narrate(n[3]):
            self.play(FadeIn(count, shift=DOWN * 0.2), run_time=1.0)
            self.play(Indicate(count[0], color=C_GOOD), run_time=1.0)

        # Kronecker product: block (i, j) of L⊗R is L_ij · R
        l3 = np.array([[1.0, 0.5, 0.2], [0.5, 0.8, 0.3], [0.2, 0.3, 0.6]])
        r3 = np.array([[1.0, 0.4, 0.1], [0.4, 0.7, 0.5], [0.1, 0.5, 0.9]])
        cs = 0.26
        Lk = cell_grid(l3, size=cs * 1.4, pos_color=C_L, vmax=1)
        Rk = cell_grid(r3, size=cs * 1.4, pos_color=C_R, vmax=1)
        kron = cell_grid(np.kron(l3, r3), size=cs, pos_color=C_GOOD, vmax=1)
        for bi in range(3):  # thin separators between blocks
            pass
        eq_row = VGroup(Lk, MathTex(r"\otimes", color=S.WHITE), Rk, MathTex("=", color=S.WHITE), kron)
        eq_row.arrange(RIGHT, buff=0.4).move_to(DOWN * 0.5)
        blocks = VGroup(*[SurroundingRectangle(VGroup(*[kron[(3 * bi + a) * 9 + 3 * bj + c]
                                                        for a in range(3) for c in range(3)]),
                                               buff=0, color=S.WHITE, stroke_width=2)
                          for bi in range(3) for bj in range(3)])
        note = text("each block = one entry of L  ×  all of R", S.CAPTION_SIZE, S.GREY)
        note.next_to(eq_row, DOWN, buff=0.45)
        with self.narrate(n[4]):
            self.play(FadeOut(VGroup(group, Lblock, Rblock, Ldim, Rdim)), run_time=0.7)
            self.play(FadeIn(Lk), FadeIn(eq_row[1]), FadeIn(Rk), FadeIn(eq_row[3]), run_time=0.8)
            anims = []
            for bi in range(3):
                for bj in range(3):
                    cells = VGroup(*[kron[(3 * bi + a) * 9 + 3 * bj + c] for a in range(3) for c in range(3)])
                    anims.append(AnimationGroup(Indicate(Lk[3 * bi + bj], color=S.WHITE, scale_factor=1.15),
                                                TransformFromCopy(Rk, cells)))
            self.play(LaggedStart(*anims, lag_ratio=0.35), run_time=3.2)
            self.play(Create(blocks), FadeIn(note), run_time=0.8)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S7_Update(ExplainerScene):
    def construct(self):
        n = NARRATION["S7_Update"]
        upd = MathTex("W", r"\;\leftarrow\;", "W", r"-\,\eta\,", r"L^{-1/4}", "G", r"R^{-1/4}").scale(1.25)
        upd[0].set_color(S.BLUE); upd[2].set_color(S.BLUE)
        upd[4].set_color(C_L); upd[5].set_color(C_GRAD); upd[6].set_color(C_R)
        upd.to_edge(UP, buff=S.EDGE_BUFF + 0.1)
        with self.narrate(n[0]):
            self.play(Write(upd), run_time=1.6)
            self.play(Indicate(upd[4], color=C_L), Indicate(upd[6], color=C_R), run_time=1.0)

        ideal = MathTex(r"\text{ideal:}\;\;", r"H^{-1/2}").scale(0.95)
        ideal[1].set_color(C_GRAD)
        approx = MathTex("H", r"\;\approx\;", r"L^{1/2}", r"\otimes", r"R^{1/2}").scale(0.95)
        approx[0].set_color(C_GRAD); approx[2].set_color(C_L); approx[4].set_color(C_R)
        roots = MathTex(r"\big(L^{1/2}\big)^{-1/2}", "=", r"L^{-1/4}").scale(0.95)
        roots[0].set_color(C_L); roots[2].set_color(C_L)
        debate = text("later work: −1/2 per side may be better (Morwani et al., 2024)", S.CAPTION_SIZE, S.GREY)
        pow_block = VGroup(ideal, approx, roots).arrange(DOWN, buff=0.35).move_to(DOWN * 0.3)
        debate.next_to(pow_block, DOWN, buff=0.45)
        with self.narrate(n[1]):
            self.play(FadeIn(ideal), run_time=0.8)
            self.play(FadeIn(approx, shift=DOWN * 0.2), run_time=1.0)
            self.play(Write(roots), run_time=1.0)
            self.play(FadeIn(debate), run_time=0.8)
        pow_block.add(debate)

        vmax = np.abs(G_NOW).max()
        g0 = cell_grid(G_NOW, size=0.45, vmax=vmax)
        g1v = np.abs(G_LEFT).max()
        g2v = np.abs(G_BOTH).max()
        g0.move_to(DOWN * 0.6)
        lab0 = MathTex("G", color=C_GRAD).next_to(g0, LEFT, buff=0.4)
        row_note = text("loud rows", S.CAPTION_SIZE, S.GREY).next_to(g0, RIGHT, buff=0.4).align_to(g0, UP)
        lab1 = MathTex(r"L^{-1/4}", "G").next_to(g0, LEFT, buff=0.4)
        lab1[0].set_color(C_L); lab1[1].set_color(C_GRAD)
        lab2 = MathTex(r"L^{-1/4}", "G", r"R^{-1/4}").next_to(g0, LEFT, buff=0.4)
        lab2[0].set_color(C_L); lab2[1].set_color(C_GRAD); lab2[2].set_color(C_R)
        bal = text("balanced", S.CAPTION_SIZE, C_GOOD).move_to(row_note, aligned_edge=LEFT)
        with self.narrate(n[2]):
            self.play(FadeOut(pow_block), run_time=0.5)
            self.play(FadeIn(g0), FadeIn(lab0), FadeIn(row_note), run_time=0.8)
            self.play(Transform(g0, refill(g0, G_LEFT, vmax=g1v)), TransformMatchingTex(lab0, lab1),
                      run_time=1.6)
            self.play(Transform(g0, refill(g0, G_BOTH, vmax=g2v)), TransformMatchingTex(lab1, lab2),
                      FadeTransform(row_note, bal), run_time=1.6)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S8_MuonInside(ExplainerScene):
    def construct(self):
        n = NARRATION["S8_MuonInside"]
        head = text("What if Shampoo had no memory?", S.HEADING_SIZE, S.WHITE).to_edge(UP, buff=S.EDGE_BUFF)
        nomem = MathTex(r"L = G G^{\top}", r"\qquad", r"R = G^{\top} G").scale(1.0)
        nomem[0].set_color(C_L); nomem[2].set_color(C_R)
        nomem.next_to(head, DOWN, buff=0.45)
        with self.narrate(n[0]):
            self.play(FadeIn(head), run_time=0.8)
            self.play(Write(nomem), run_time=1.2)

        svd = MathTex(r"G = U S V^{\top}", color=C_GRAD).scale(0.95)
        lpow = MathTex(r"L^{-1/4} = U S^{-1/2} U^{\top}", color=C_L).scale(0.95)
        rpow = MathTex(r"R^{-1/4} = V S^{-1/2} V^{\top}", color=C_R).scale(0.95)
        facts = VGroup(svd, lpow, rpow).arrange(DOWN, buff=0.28).next_to(nomem, DOWN, buff=0.45)
        with self.narrate(n[1]):
            self.play(Write(svd), run_time=1.0)
            self.play(Write(lpow), run_time=1.4)
            self.play(Write(rpow), run_time=1.4)

        prod = MathTex(r"U S^{-1/2}", r"U^{\top} U", r"S", r"V^{\top} V", r"S^{-1/2} V^{\top}").scale(1.1)
        prod.next_to(facts, DOWN, buff=0.55)
        res = MathTex("=", "U", r"V^{\top}").scale(1.5)
        res[1].set_color(S.PURPLE); res[2].set_color(S.PINK)
        with self.narrate(n[2]):
            self.play(Write(prod), run_time=1.4)
            self.play(prod[1].animate.set_opacity(0.2), prod[3].animate.set_opacity(0.2), run_time=0.8)
            self.play(Indicate(VGroup(prod[0][1:], prod[2], prod[4][:4]), color=C_GOOD), run_time=1.0)
            res.next_to(prod, DOWN, buff=0.35)
            self.play(Write(res), run_time=1.0)

        card = VGroup(text("Muon", S.TITLE_SIZE, C_GOOD),
                      text("=  Shampoo  −  memory", S.HEADING_SIZE, S.WHITE)).arrange(RIGHT, buff=0.4)
        circle_cb = unit_circle(ORIGIN, 0.9)
        circle_cb.apply_matrix(rot(40) @ np.diag([2.0, 0.15]) @ rot(-40))
        circle_cb[0].set_color(C_GRAD)
        target = unit_circle(ORIGIN, 0.9).apply_matrix(rot(40)).set_color(C_GOOD)
        circle_grp = VGroup(circle_cb)
        with self.narrate(n[3]):
            self.play(FadeOut(VGroup(head, nomem, facts, prod)), res.animate.move_to(UP * 2.4), run_time=0.8)
            card.move_to(UP * 0.9)
            self.play(FadeIn(card, shift=UP * 0.2), run_time=1.0)
            circle_grp.move_to(DOWN * 1.6)
            target.move_to(DOWN * 1.6)
            self.play(Create(circle_cb), run_time=0.8)
            self.play(Transform(circle_cb, target), run_time=1.4)

        # memory: a stack of past gradients feeding L
        stack = VGroup(*[RoundedRectangle(corner_radius=0.05, width=0.9, height=0.6, stroke_color=C_GRAD,
                                          fill_color=C_GRAD, fill_opacity=0.15 + 0.06 * i)
                         for i in range(8)]).arrange(RIGHT, buff=0.12)
        stack.move_to(DOWN * 2.5)
        slab = MathTex(r"L = \textstyle\sum_t G_t G_t^{\top}", color=C_L).scale(0.9).next_to(stack, UP, buff=0.3)
        with self.narrate(n[4]):
            self.play(FadeOut(circle_cb), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(s, shift=RIGHT * 0.3) for s in stack], lag_ratio=0.15),
                      FadeIn(slab), run_time=2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S9_Practice(ExplainerScene):
    def construct(self):
        n = NARRATION["S9_Practice"]
        root = MathTex(r"L^{-1/4},\; R^{-1/4}", color=S.WHITE).scale(1.2)
        why = text("need an eigendecomposition: slow", S.BODY_SIZE, C_GRAD)
        top = VGroup(root, why).arrange(DOWN, buff=0.3).to_edge(UP, buff=S.EDGE_BUFF + 0.2)
        with self.narrate(n[0]):
            self.play(Write(root), run_time=1.0)
            self.play(FadeIn(why), run_time=0.8)

        line = NumberLine(x_range=[0, 400, 25], length=11, color=S.GREY, include_ticks=True)
        line.move_to(DOWN * 0.2)
        steps_lab = text("training steps", S.CAPTION_SIZE, S.GREY).next_to(line, DOWN, buff=0.25)
        marks = VGroup(*[Triangle(color=C_GOOD, fill_opacity=1).scale(0.12).rotate(PI)
                         .next_to(line.n2p(x), UP, buff=0.08) for x in (0, 100, 200, 300, 400)])
        rec = text("recompute the roots every so often", S.CAPTION_SIZE, C_GOOD).next_to(marks, UP, buff=0.25)
        rec_note = text("(every few hundred steps, off to the side)", 20, S.GREY)
        graft = VGroup(text("grafting:", S.BODY_SIZE, S.WHITE),
                       text("direction from Shampoo,  step size from AdaGrad / Adam", S.BODY_SIZE - 2, C_ADAM))
        graft.arrange(RIGHT, buff=0.25).next_to(steps_lab, DOWN, buff=0.6)
        with self.narrate(n[1]):
            self.play(Create(line), FadeIn(steps_lab), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.2) for m in marks], lag_ratio=0.2),
                      FadeIn(rec), run_time=1.4)
            rec_note.next_to(rec, UP, buff=0.12)
            self.play(FadeIn(rec_note), run_time=0.5)
            self.play(FadeIn(graft, shift=UP * 0.2), run_time=1.0)

        c1 = stat_card("Production", "Google search ads model", "Anil et al., “On the Factory Floor”, 2022")
        c2 = stat_card("28% faster", "AlgoPerf 2024, external tuning: 1st place",
                       "MLCommons, Aug 2024 (Distributed Shampoo, Meta)")
        for c_ in (c1, c2):
            c_.scale_to_fit_width(6.0)
        VGroup(c1, c2).arrange(RIGHT, buff=0.5).move_to(DOWN * 0.2)
        with self.narrate(n[2]):
            self.play(FadeOut(VGroup(top, line, steps_lab, marks, rec, rec_note, graft)), run_time=0.6)
            self.play(FadeIn(c1, shift=UP * 0.3), run_time=1.0)
        with self.narrate(n[3]):
            self.play(FadeIn(c2, shift=UP * 0.3), run_time=1.0)
        self.play(FadeOut(c1, c2), run_time=0.8)


# ═════════════════════════════════════════════════════════════════════════
class S10_Payoff(ExplainerScene):
    def construct(self):
        n = NARRATION["S10_Payoff"]
        q = question_card("Given the gradient, what step do we take?")
        with self.narrate(n[0]):
            self.play(FadeIn(q, shift=DOWN * 0.3), run_time=1.0)

        adam = VGroup(text("Adam", S.HEADING_SIZE, C_ADAM),
                      text("every number gets its own step size", S.BODY_SIZE, S.WHITE)).arrange(DOWN, buff=0.2)
        adam.move_to(UP * 1.3)
        with self.narrate(n[1]):
            self.play(FadeIn(adam, shift=UP * 0.2), run_time=1.0)

        cont = contours().scale(0.45, about_point=C).shift(DOWN * 0.5)
        shampoo = VGroup(text("Shampoo", S.HEADING_SIZE, C_GOOD),
                         text("reshape the space, using rows and columns", S.BODY_SIZE, S.WHITE)
                         ).arrange(DOWN, buff=0.2)
        shampoo.to_edge(DOWN, buff=S.EDGE_BUFF + 0.1)
        ctr = cont.get_center()
        with self.narrate(n[2]):
            self.play(adam.animate.set_opacity(0.4), Create(cont), run_time=1.2)
            self.play(cont.animate.set_color(C_GOOD), run_time=0.5)  # colour first; one animation per mobject
            self.play(ApplyMatrix(H_HALF, cont, about_point=ctr), run_time=2.0)
            self.play(FadeIn(shampoo, shift=UP * 0.2), run_time=1.0)
        self.wait(1.5)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.2)
