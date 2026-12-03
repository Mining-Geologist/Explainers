from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.svm_margin_short.narration import NARRATION

O=np.array([-.12,.55,0])
A=np.array([[-.55,-.75],[-.55,.55],[-1.2,-.35],[-1.05,.9],[-1.25,.35]])
B=np.array([[.55,-.55],[.55,.75],[1.2,.3],[1.05,-.95],[1.3,-.25]])
ang=.25
R=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]])
A=A@R.T; B=B@R.T
def pos(p):return O+np.array([p[0],p[1],0])
def dots(p,c):return VGroup(*[Dot(pos(x),radius=.065,color=c) for x in p])
def grid():
    return VGroup(*[Line(pos([i,-1.45]),pos([i,1.45]),color=S.DIM,stroke_width=.7) for i in np.arange(-1.4,1.41,.4)],*[Line(pos([-1.45,i]),pos([1.45,i]),color=S.DIM,stroke_width=.7) for i in np.arange(-1.4,1.41,.4)])
def params(a):
    u=np.array([np.cos(a),np.sin(a)])
    lo=max(A@u);hi=min(B@u)
    return u,lo,hi
def line(a,k=0,col=S.WHITE,dash=False):
    u,lo,hi=params(a);v=np.array([-u[1],u[0]])
    x=(lo+hi)/2+k*(hi-lo)/2
    cls=DashedLine if dash else Line
    return cls(pos(x*u-1.38*v),pos(x*u+1.38*v),color=col,stroke_width=2.4)
def margin(a):
    u,lo,hi=params(a);v=np.array([-u[1],u[0]])
    return Polygon(*[pos(x*u+y*v) for x,y in [(lo,-1.38),(hi,-1.38),(hi,1.38),(lo,1.38)]],stroke_width=0,fill_color=S.TEAL,fill_opacity=.14)
def width(a):
    _,lo,hi=params(a);return hi-lo
assert np.isclose(width(ang),1.1)
assert all(width(a)<=width(ang)+1e-8 for a in np.linspace(-.1,.6,100))
class S1_Boundary(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Boundary"];h=title("Which boundary is best?");g=grid();d=dots(A,S.BLUE);e=dots(B,S.YELLOW)
        with self.beat(n[0],"Two classes of data"):
            self.play(FadeIn(h),Create(g),LaggedStart(*[FadeIn(x,scale=1.5) for x in [*d,*e]],lag_ratio=.09),run_time=2.5)
            q=Dot(pos([.15,.1]),color=S.WHITE);self.play(FadeIn(q),Flash(q));self.play(FadeOut(q))
        l=line(-.1)
        with self.beat(n[1],"Many lines separate the data"):
            self.play(Create(l));self.play(Transform(l,line(.6)),run_time=2);self.play(Transform(l,line(0)),run_time=2)
        with self.beat(n[2],"Find the widest margin"):
            self.play(Transform(l,line(ang)),run_time=2);self.play(FadeIn(margin(ang)));self.wait(1.5)
class S2_Margin(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Margin"];h=title("Maximize the margin");a=ValueTracker(-.1)
        m=always_redraw(lambda:margin(a.get_value()));l=always_redraw(lambda:line(a.get_value()));edges=always_redraw(lambda:VGroup(line(a.get_value(),-1,S.BLUE,True),line(a.get_value(),1,S.YELLOW,True)))
        self.add(h,grid(),m,dots(A,S.BLUE),dots(B,S.YELLOW),l)
        with self.beat(n[0],"Closest points set the margin"):
            self.play(FadeIn(edges));self.wait(1.5)
        with self.beat(n[1],"Wider is better"):
            read=card(f"Margin: {width(-.1):.2f}",-1.55,S.TEAL,30);self.play(FadeIn(read))
            for x in [0,.12,ang]:
                self.play(a.animate.set_value(x),Transform(read,card(f"Margin: {width(x):.2f}",-1.55,S.TEAL,30)),run_time=1.8)
        with self.beat(n[2],"These are the support vectors"):
            rings=VGroup(*[Circle(radius=.115,color=S.WHITE,stroke_width=2).move_to(pos(p)) for p in [*A[:2],*B[:2]]])
            self.play(LaggedStart(*[Create(x) for x in rings],lag_ratio=.2));self.play(Indicate(rings));self.wait(1.5)
I=np.array([[.43*np.cos(a),.43*np.sin(a)] for a in np.linspace(0,TAU,8,endpoint=False)])
J=np.array([[1.14*np.cos(a),1.14*np.sin(a)] for a in np.linspace(0,TAU,14,endpoint=False)])
# Oblique projection of (x,y,z) for a mobile-safe 3D-style diagram.
def lift(p,z):return O+np.array([.78*p[0]+.35*p[1],.30*p[1]+1.05*z-.55,0])
def lifted(P,c,f):
    return VGroup(*[Dot(lift(p,f*np.dot(p,p)),radius=.058,color=c) for p in P])
def plane(z):
    return Polygon(*[lift(np.array(p),z) for p in [(-1.3,-1.3),(1.3,-1.3),(1.3,1.3),(-1.3,1.3)]],stroke_color=S.TEAL,stroke_width=1.6,fill_color=S.TEAL,fill_opacity=.2)
class S3_Kernel(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Kernel"];h=title("What if a line fails?");g=grid();d=dots(I,S.BLUE);e=dots(J,S.YELLOW)
        with self.beat(n[0],"No straight line separates these"):
            self.play(FadeIn(h),Create(g),FadeIn(d),FadeIn(e));l=ruler_line=Line(pos([-1.35,0]),pos([1.35,0]),color=S.WHITE);self.play(Create(l));self.play(Rotate(l,PI*.7,about_point=O),run_time=2);self.play(FadeOut(l))
        with self.beat(n[1],"Lift using squared distance"):
            self.play(FadeOut(g),Transform(d,lifted(I,S.BLUE,0)),Transform(e,lifted(J,S.YELLOW,0)),run_time=1.5)
            floor=plane(0);self.play(FadeIn(floor));self.play(Transform(d,lifted(I,S.BLUE,1)),Transform(e,lifted(J,S.YELLOW,1)),run_time=3)
            z=at(label("z = x² + y²",28,S.WHITE),-.12,-1.55);self.play(FadeIn(z))
        with self.beat(n[2],"A flat separator becomes a circle"):
            p=plane(.65);self.play(FadeIn(p));self.wait(2)
            self.play(FadeOut(p),FadeOut(floor),FadeOut(z),Transform(d,dots(I,S.BLUE)),Transform(e,dots(J,S.YELLOW)),run_time=2.5)
            self.play(Create(Circle(radius=np.sqrt(.65),color=S.TEAL,stroke_width=3).move_to(O)));self.wait(1.5)
class S4_Result(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Result"];h=title("Support Vector Machine")
        with self.beat(n[0],"The kernel trick"):
            self.play(FadeIn(h),FadeIn(dots(I,S.BLUE)),FadeIn(dots(J,S.YELLOW)),Create(Circle(radius=np.sqrt(.65),color=S.TEAL).move_to(O)))
        with self.beat(n[1],"Real data can overlap"):
            old=[x for x in self.mobjects if x is not h and x.get_center()[1]>-2.5]
            if old:self.play(*[FadeOut(x) for x in old])
            a=dots(A,S.BLUE);b=dots(B,S.YELLOW);out=Dot(pos([.8,.1]),color=S.BLUE,radius=.065)
            self.play(FadeIn(a),FadeIn(b),FadeIn(out),Create(line(ang)),Create(line(ang,-1,S.BLUE,True)),Create(line(ang,1,S.YELLOW,True)))
            self.play(Flash(out))
        with self.beat(n[2],"A boundary with room to spare"):
            self.play(FadeIn(card("Maximum margin",-1.55,S.TEAL,30)));self.wait(1.5)
