from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.knn_classification_short.narration import NARRATION

P=np.array([[1,0],[0,2],[0,-3],[-4,0],[3,4],[-5,-3],[5,-4]],float)
C=np.array([0,1,1,0,0,1,0])
def order(scale=1):
    return np.argsort(np.linalg.norm(P*np.array([scale,1]),axis=1))
assert list(order()[:5])==[0,1,2,3,4]
assert np.allclose(np.linalg.norm(P[order()[:5]],axis=1),[1,2,3,4,5])
assert [int(C[order()[:k]].sum()) for k in [1,3,5]]==[0,2,2]
assert order(10)[0]==1
CENTER=np.array([-.12,.35,0])
U=.265
def point(p):
    return CENTER+np.array([p[0]*U,p[1]*U,0])
def glyph(i):
    col=S.BLUE if C[i]==0 else S.YELLOW
    shape=Circle(radius=.075) if C[i]==0 else Square(side_length=.145)
    return shape.set_stroke(col,2).set_fill(col,1).move_to(point(P[i]))
def setup(scene,heading):
    h=title(heading)
    grid=VGroup(*[Line(point([i,-5]),point([i,5]),stroke_width=.65,color=S.DIM) for i in range(-5,6)],
                *[Line(point([-5,i]),point([5,i]),stroke_width=.65,color=S.DIM) for i in range(-5,6)])
    dots=VGroup(*[glyph(i) for i in range(len(P))])
    q=Dot(CENTER,radius=.075,color=S.WHITE)
    scene.add(h,grid,dots,q)
    return h,grid,dots,q
def links(k):
    return VGroup(*[Line(CENTER,point(P[i]),color=S.BLUE if C[i]==0 else S.YELLOW,stroke_width=2.5) for i in order()[:k]])
def ring(k):
    return Circle(radius=U*np.linalg.norm(P[order()[k-1]])+.06,color=S.WHITE,stroke_width=1.4).move_to(CENTER)
def vote(k):
    gold=int(C[order()[:k]].sum())
    return card(f"Blue {k-gold}  •  Gold {gold}",-1.75,S.YELLOW if gold>k/2 else S.BLUE,30)

class S1_Query(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Query"]
        h,g,d,q=setup(self,"Which class is it?")
        self.remove(d,q)
        with self.beat(n[0],"Two classes of examples"):
            self.play(LaggedStart(*[FadeIn(x,scale=1.4) for x in d],lag_ratio=.12),run_time=1.6)
        with self.beat(n[1],"Predict the white point"):
            self.play(FadeIn(q,scale=2),run_time=.6)
            lines=links(5)
            self.play(LaggedStart(*[Create(x) for x in lines],lag_ratio=.12),run_time=1.6)
            self.play(FadeOut(lines),run_time=.5)

class S2_Vote(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Vote"]
        h,g,d,q=setup(self,"Let the neighbors vote")
        l=links(1);r=ring(1);v=vote(1)
        with self.beat(n[0],"K = 1"):
            self.play(Create(l),Create(r),FadeIn(v),run_time=1.2)
        with self.beat(n[1],"K = 3"):
            self.play(Transform(l,links(3)),Transform(r,ring(3)),FadeOut(v),run_time=1.5)
            self.wait(1.6)
        with self.beat(n[2],"Majority vote: gold"):
            v=vote(3)
            self.play(FadeIn(v),q.animate.set_color(S.YELLOW),run_time=.9)

class S3_Change(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Change"]
        h,g,d,q=setup(self,"Change K, change the vote")
        l=links(3);r=ring(3);v=vote(3)
        q.set_color(S.YELLOW)
        self.add(l,r,v)
        with self.beat(n[0],"K = 5"):
            self.play(Transform(l,links(5)),Transform(r,ring(5)),Transform(v,vote(5)),q.animate.set_color(S.BLUE),run_time=2)
        with self.beat(n[1],"Choose K using validation"):
            self.play(Indicate(r,color=S.WHITE),run_time=.8)

class S4_Scale(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Scale"]
        h,g,d,q=setup(self,"Distance depends on scale")
        l=links(1);self.add(l)
        with self.beat(n[0],"Stretch the horizontal feature"):
            self.play(FadeOut(l),run_time=.4)
            # Normalize the display uniformly after stretching, to fit portrait.
            def dest(p):return CENTER+np.array([p[0]*.265,p[1]*.0265,0])
            self.play(FadeOut(g),*[x.animate.move_to(dest(p)) for x,p in zip(d,P)],run_time=2)
            self.play(Create(Line(CENTER,dest(P[1]),color=S.YELLOW,stroke_width=3)),run_time=.8)
        with self.beat(n[1],"Feature scaling matters"):
            self.play(Indicate(d[1],color=S.YELLOW),run_time=.8)
        with self.beat(n[2],"K nearest neighbors"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5],run_time=.5)
            self.play(FadeIn(title("K nearest neighbors")),FadeIn(card("1. Measure distance",1.25,S.WHITE,32)),run_time=.8)
            self.play(FadeIn(card("2. Find K neighbors",.05,S.BLUE,32)),run_time=.8)
            self.play(FadeIn(card("3. Vote",-1.15,S.YELLOW,32)),run_time=.8)
