"""Ordinary kriging: an original, synthetic gold-grade example."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manim import *
from explainer import style as S
from explainer.components import ExplainerScene, text, title_card
from videos.ordinary_kriging.narration import NARRATION

X = np.array([0., 1., 8.])
Z = np.array([1., 2., 8.])
TARGET = 4.
SCALE = 4.
C = np.exp(-np.abs(X[:, None] - X[None, :]) / SCALE)
A = np.block([[C, np.ones((3, 1))], [np.ones((1, 3)), np.zeros((1, 1))]])

def solve(x):
    c = np.exp(-np.abs(X - x) / SCALE)
    sol = np.linalg.solve(A, np.r_[c, 1.])
    w, mu = sol[:3], sol[-1]
    return w, mu, float(w @ Z), max(0., float(1 - w @ c - mu))

W, MU, EST, VAR = solve(TARGET)
IDW = np.abs(X - TARGET) ** -2
IDW /= IDW.sum()
assert np.isclose(W.sum(), 1)
assert np.isclose(EST, 4.475255302380605)
assert np.isclose(VAR, .7368110336380588)

def txt(s, size=30, col=S.WHITE, width=12.6, **kw):
    t = text(s, size, col, **kw)
    if t.width > width:
        t.scale_to_fit_width(width)
    return t

def head(s):
    return txt(s, 43, S.WHITE, weight="BOLD").to_edge(UP, buff=.43)

def foot(s, col=S.GREY):
    return txt(s, 24, col).to_edge(DOWN, buff=.42)

def math(s, col=S.WHITE, size=1):
    return MathTex(s, color=col).scale(size)

def place(m, x, y):
    return m.move_to(np.array([x, y, 0.]))

def box_label(s, col=S.YELLOW, size=32):
    t = txt(s, size, col, width=11.9)
    b = RoundedRectangle(width=t.width+.55, height=t.height+.38,
                         corner_radius=.14, stroke_color=col, stroke_width=2,
                         fill_color=S.BG, fill_opacity=.95)
    return VGroup(b, t)

def transect(center_y=.2):
    def p(x):
        return np.array([-5.2 + 1.3*x, center_y, 0.])
    line = Line(p(0)+LEFT*.35, p(8)+RIGHT*.35, color=S.GREY, stroke_width=2)
    ticks = VGroup(*[Line(p(x)+UP*.07,p(x)+DOWN*.07,color=S.DIM) for x in range(9)])
    dots = VGroup(*[Dot(p(x), color=S.BLUE, radius=.11) for x in X])
    # Stagger the two clustered labels so they cannot overlap.
    labs = VGroup(*[txt(f"{name}: {z:g}", 30, S.BLUE).next_to(dot, UP if i!=1 else DOWN,buff=.25)
                    for i,(name,z,dot) in enumerate(zip("ABC",Z,dots))])
    target = Circle(radius=.14,color=S.YELLOW,stroke_width=3).move_to(p(TARGET))
    tl = txt("?",40,S.YELLOW).next_to(target, UP,buff=.22)
    dist = VGroup(*[txt(str(i),18,S.GREY).move_to(p(i)+DOWN*.48) for i in [0,4,8]])
    return VGroup(line,ticks,dist), dots, labs, VGroup(target,tl), p

def weightbars(w, y=-1.35, col=S.TEAL):
    groups=VGroup()
    for i,(name,v) in enumerate(zip("ABC",w)):
        cx=-3.6+3.6*i
        base=place(Rectangle(width=2.65,height=.20,stroke_color=S.DIM,stroke_width=1),cx,y)
        fill=Rectangle(width=max(2.65*float(v),.01),height=.20,stroke_width=0,
                       fill_color=col,fill_opacity=.95).align_to(base,LEFT).match_y(base)
        label=txt(f"{name}   {100*v:.1f}%",27,col).next_to(base,UP,buff=.18)
        groups.add(VGroup(base,fill,label))
    return groups

def graph(ymax, ylabel):
    ax=Axes(x_range=[0,8,2], y_range=[0,ymax,ymax/4],
            x_length=9.7,y_length=4.15,tips=False,
            axis_config={"color":S.GREY,"include_numbers":True,"font_size":22},
            x_axis_config={"numbers_to_include":[0,2,4,6,8]}).move_to(LEFT*.3+DOWN*.35)
    xl=txt("Distance (m)",23,S.GREY).next_to(ax,DOWN,buff=.19)
    yl=txt(ylabel,23,S.GREY).next_to(ax,UP,buff=.18)
    return ax,VGroup(xl,yl)

class S1_Question(ExplainerScene):
    def construct(self):
        n=NARRATION["S1_Question"]
        h=head("Three assays. One unknown grade.")
        base,dots,labs,target,p=transect()
        unit=foot("Synthetic gold assays (g/t) along an 8 m transect")
        with self.narrate(n[0]):
            self.play(FadeIn(h),Create(base),FadeIn(unit),run_time=1.5)
            self.play(LaggedStart(*[FadeIn(VGroup(d,l)) for d,l in zip(dots,labs)],lag_ratio=.4),run_time=2.6)
            self.play(FadeIn(target,scale=1.3))
        cluster=RoundedRectangle(width=2.25,height=2.15,corner_radius=.2,stroke_color=S.TEAL,stroke_width=2).move_to((p(0)+p(1))/2)
        ct=txt("Shared information?",27,S.TEAL).next_to(cluster,UP,buff=.2)
        with self.narrate(n[1]):
            self.play(Create(cluster),FadeIn(ct),run_time=1.5)
            self.play(Indicate(target,color=S.YELLOW))
        q=box_label("How can we estimate what we cannot see?")
        with self.narrate(n[2]):
            self.play(FadeOut(cluster,ct),FadeIn(q.move_to(DOWN*2.05)))
            self.wait(S.PONDER)
            self.play(FadeOut(h,base,dots,labs,target,unit,q))
            self.play(FadeIn(title_card("Ordinary kriging","Information in the spaces between samples")))

class S2_Distance(ExplainerScene):
    def construct(self):
        n=NARRATION["S2_Distance"]
        h=head("Why distance alone is not enough")
        base,dots,labs,target,p=transect(1.05)
        eq=place(math(r"(1+2+8)/3=3.67",S.YELLOW,1.05),0,-1.4)
        subtitle=foot("Equal weights: 1/3 each")
        with self.narrate(n[0]):
            self.play(FadeIn(h,base,dots,labs,target),Write(eq),FadeIn(subtitle),run_time=1.8)
        bars=weightbars(IDW,-1.25,S.ORANGE)
        result=place(math(r"\hat z_{\mathrm{IDW}}=3.32\ \mathrm{g/t}",S.YELLOW),0,-2.42)
        with self.narrate(n[1]):
            self.play(FadeOut(eq,subtitle),FadeIn(bars),Write(result),run_time=1.7)
        bridge=ArcBetweenPoints(p(0)+UP*.16,p(1)+UP*.16,angle=-PI/2,color=S.TEAL,stroke_width=4)
        note=place(txt("A and B are only 1 m apart",28,S.TEAL),-3.8,2.4)
        with self.narrate(n[2]):
            self.play(Create(bridge),FadeIn(note))
            self.play(Indicate(dots[0],color=S.TEAL),Indicate(dots[1],color=S.TEAL))
        with self.narrate(n[3]):
            self.play(FadeOut(bars,result),FadeIn(box_label("How similar should two locations be?",S.YELLOW).move_to(DOWN*1.7)))
            self.wait(S.PONDER)

class S3_Continuity(ExplainerScene):
    def construct(self):
        n=NARRATION["S3_Continuity"]
        h=head("Measure spatial continuity")
        left=place(Dot(color=S.BLUE,radius=.15),-3,.2)
        right=place(Dot(color=S.BLUE,radius=.15),-2,.2)
        link=always_redraw(lambda: Line(left.get_center(),right.get_center(),color=S.TEAL,stroke_width=4,buff=.16))
        lab=place(txt("Separation h",30,S.TEAL),0,-1.3)
        with self.narrate(n[0]):
            self.play(FadeIn(h,left,right,lab),Create(link))
            self.play(right.animate.move_to(RIGHT*3+UP*.2),run_time=3)
        eq=place(math(r"\hat\gamma(h)=\frac{1}{2N(h)}\sum [z(u_i)-z(u_i+h)]^2",S.WHITE,.95),0,0)
        with self.narrate(n[1]):
            self.play(FadeOut(left,right,link,lab),Write(eq))
            self.play(FadeIn(foot("Group pairs by lag distance and direction")))
        ax,labs=graph(1.2,"Semivariance")
        curve=ax.plot(lambda x:1-np.exp(-x/SCALE),x_range=[0,8],color=S.TEAL,stroke_width=4)
        sill=DashedLine(ax.c2p(0,1),ax.c2p(8,1),color=S.GREY)
        formula=place(math(r"\gamma(h)=1-e^{-h/4}",S.TEAL,.85),3.3,2.45)
        with self.narrate(n[2]):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not h])
            self.play(Create(ax),FadeIn(labs),Create(sill),Write(formula),run_time=1.5)
            self.play(Create(curve),run_time=2)
        cov=ax.plot(lambda x:np.exp(-x/SCALE),x_range=[0,8],color=S.PURPLE,stroke_width=4)
        covf=place(math(r"C(h)=e^{-h/4}",S.PURPLE,.85),-3.4,2.45)
        with self.narrate(n[3]):
            self.play(Create(cov),Write(covf),run_time=2)
            self.play(Indicate(covf))

class S4_Redundancy(ExplainerScene):
    def construct(self):
        n=NARRATION["S4_Redundancy"]
        h=head("The sample geometry becomes a matrix")
        base,dots,labs,target,p=transect(1.15)
        ab=ArcBetweenPoints(p(0)+UP*.14,p(1)+UP*.14,angle=-PI/2,color=S.TEAL,stroke_width=4)
        ac=ArcBetweenPoints(p(0)+DOWN*.13,p(8)+DOWN*.13,angle=.35,color=S.PURPLE,stroke_width=3)
        a=place(math(r"C_{AB}=e^{-1/4}=0.78",S.TEAL),-3.4,-1.2)
        b=place(math(r"C_{AC}=e^{-8/4}=0.14",S.PURPLE),3.4,-1.2)
        with self.narrate(n[0]):
            self.play(FadeIn(h,base,dots,labs,target))
            self.play(Create(ab),Create(ac),run_time=1.6)
        with self.narrate(n[1]):
            self.play(Write(a),Write(b),run_time=1.7)
            self.play(Indicate(a),Indicate(b))
        mat=Matrix([[f"{v:.2f}" for v in row] for row in C]).scale(.86).set_color(S.PURPLE).move_to(LEFT*3.0+DOWN*.25)
        ml=txt("Sample ↔ sample",29,S.PURPLE).next_to(mat,UP,buff=.3)
        with self.narrate(n[2]):
            self.play(FadeOut(base,dots,labs,target,ab,ac,a,b),FadeIn(mat,ml),run_time=1.5)
        c=np.exp(-np.abs(X-TARGET)/SCALE)
        vec=Matrix([[f"{v:.2f}"] for v in c]).scale(.86).set_color(S.YELLOW).move_to(RIGHT*3.3+DOWN*.25)
        vl=txt("Sample ↔ target",29,S.YELLOW).next_to(vec,UP,buff=.3)
        with self.narrate(n[3]):
            self.play(FadeIn(vec,vl),run_time=1.5)
            self.play(FadeIn(foot("All entries come from the same covariance model")))

class S5_Weights(ExplainerScene):
    def construct(self):
        n=NARRATION["S5_Weights"]
        h=head("Find the optimal weights")
        eq=place(math(r"\hat z=w_Az_A+w_Bz_B+w_Cz_C",S.WHITE,1.15),0,1.25)
        eq.set_color_by_tex("w",S.TEAL)
        with self.narrate(n[0]):
            self.play(FadeIn(h),Write(eq))
        con=place(math(r"w_A+w_B+w_C=1",S.TEAL,1.2),0,-.55)
        with self.narrate(n[1]):
            self.play(Write(con),run_time=1.4)
            self.play(Indicate(con))
        goal=box_label("Minimize prediction error variance",S.YELLOW).move_to(DOWN*2)
        with self.narrate(n[2]):
            self.play(FadeIn(goal))
            self.wait(S.PONDER)
        matrix=Matrix([[f"{v:.2f}" if j<3 and i<3 else str(int(v)) for j,v in enumerate(row)] for i,row in enumerate(A)]).scale(.73)
        matrix.set_color(S.PURPLE)
        entries=matrix.get_entries()
        for i in [3,7,11,12,13,14,15]:
            entries[i].set_color(S.TEAL)
        wvec=Matrix([["w_A"],["w_B"],["w_C"],[r"\mu"]]).scale(.73).set_color(S.TEAL)
        c=np.exp(-np.abs(X-TARGET)/SCALE)
        rhs=Matrix([[f"{v:.2f}"] for v in c]+[["1"]]).scale(.73).set_color(S.YELLOW)
        system=VGroup(matrix,wvec,math("="),rhs).arrange(RIGHT,buff=.32).move_to(UP*.15)
        if system.width>12: system.scale_to_fit_width(12)
        with self.narrate(n[3]):
            self.play(FadeOut(eq,con,goal),FadeIn(system),run_time=1.8)
            self.play(FadeIn(foot("Covariance equations + sum-to-one constraint")))
        wb=weightbars(W,-1.45)
        with self.narrate(n[4]):
            self.play(system.animate.scale(.73).move_to(UP*1.05),FadeIn(wb),run_time=1.8)
            self.play(Indicate(wb[2],color=S.YELLOW))

class S6_Estimate(ExplainerScene):
    def construct(self):
        n=NARRATION["S6_Estimate"]
        h=head("From weights to a gold grade")
        base,dots,labs,target,p=transect(1.25)
        eq=place(math(r"0.0874(1)+0.4855(2)+0.4271(8)",S.WHITE,1.0),0,-.85)
        result=place(math(r"\hat z=4.48\ \mathrm{g/t}",S.YELLOW,1.5),0,-2)
        with self.narrate(n[0]):
            self.play(FadeIn(h,base,dots,labs,target))
            self.play(Write(eq),run_time=1.7)
            self.play(Write(result),run_time=1.3)
        compare=place(txt("IDW: 3.32 g/t     |     Ordinary kriging: 4.48 g/t",28,S.TEAL),0,-3.1)
        with self.narrate(n[1]):
            self.play(FadeIn(compare))
            self.play(Indicate(result))
        ax,labels=graph(8,"Predicted grade (g/t)")
        curve=ax.plot(lambda x:solve(x)[2],x_range=[0,8],color=S.YELLOW,stroke_width=4)
        sd=VGroup(*[Dot(ax.c2p(x,z),color=S.BLUE,radius=.09) for x,z in zip(X,Z)])
        t=ValueTracker(0)
        marker=always_redraw(lambda: Dot(ax.c2p(t.get_value(),solve(t.get_value())[2]),color=S.YELLOW,radius=.10))
        with self.narrate(n[2]):
            self.play(FadeOut(base,dots,labs,target,eq,result,compare),Create(ax),FadeIn(labels,sd))
            self.play(Create(curve),run_time=3)
            self.add(marker)
            self.play(t.animate.set_value(8),run_time=4,rate_func=linear)

class S7_Uncertainty(ExplainerScene):
    def construct(self):
        n=NARRATION["S7_Uncertainty"]
        h=head("How uncertain is our prediction?")
        f=place(math(r"\sigma_K^2=C(0)-w^\top c-\mu",S.WHITE,1.25),0,1.15)
        with self.narrate(n[0]):
            self.play(FadeIn(h),Write(f))
        v=place(math(r"\sigma_K^2=0.737\ (\mathrm{g/t})^2",S.PURPLE,1.1),0,-.3)
        sd=place(math(r"\sigma_K=0.858\ \mathrm{g/t}",S.PURPLE,1.1),0,-1.5)
        with self.narrate(n[1]):
            self.play(Write(v),Write(sd),run_time=1.8)
        ax,labels=graph(1,"Kriging variance (g/t)²")
        curve=ax.plot(lambda x:solve(x)[3],x_range=[0,8],color=S.PURPLE,stroke_width=4)
        dots=VGroup(*[Dot(ax.c2p(x,0),color=S.BLUE,radius=.09) for x in X])
        point=Dot(ax.c2p(TARGET,VAR),color=S.YELLOW,radius=.11)
        line=DashedLine(ax.c2p(TARGET,0),point.get_center(),color=S.YELLOW)
        with self.narrate(n[2]):
            self.play(FadeOut(f,v,sd),Create(ax),FadeIn(labels,dots))
            self.play(Create(curve),run_time=3)
            self.play(Create(line),FadeIn(point))
        note=foot("Model-based uncertainty, not the actual unknown error",S.PURPLE)
        with self.narrate(n[3]):
            self.play(FadeOut(labels[0]),FadeIn(note))
            self.play(Indicate(point))

class S8_Payoff(ExplainerScene):
    def construct(self):
        n=NARRATION["S8_Payoff"]
        h=head("From a toy example to a resource estimate")
        cards=VGroup(*[box_label(s,c,29) for s,c in [
            ("Geological domains",S.BLUE),("Directional variograms",S.PURPLE),
            ("Search and block support",S.TEAL),("Validation and uncertainty",S.GREEN)
        ]]).arrange(DOWN,buff=.35).move_to(DOWN*.1)
        with self.narrate(n[0]):
            self.play(FadeIn(h),LaggedStart(*[FadeIn(c,shift=UP*.15) for c in cards],lag_ratio=.3),run_time=3)
        flow=VGroup(box_label("Spatial model",S.PURPLE),box_label("Geometry",S.BLUE),box_label("Optimal weights",S.TEAL)).arrange(RIGHT,buff=.55)
        if flow.width>12.5: flow.scale_to_fit_width(12.5)
        flow.move_to(UP*.75)
        con=place(math(r"\sum_i w_i=1",S.TEAL,1.2),-3,-1.1)
        goal=place(txt("Minimum error variance",30,S.YELLOW),3,-1.1)
        with self.narrate(n[1]):
            self.play(FadeOut(cards),LaggedStart(*[FadeIn(c) for c in flow],lag_ratio=.3),run_time=2)
            self.play(Write(con),FadeIn(goal))
        end=title_card("Ordinary kriging","Information in the spaces between samples")
        ref=foot("Sources: Geostatistics Lessons | Isaaks & Srivastava (1989)")
        with self.narrate(n[2]):
            self.play(FadeOut(h,flow,con,goal),FadeIn(end),run_time=1.5)
            self.play(FadeIn(ref))
