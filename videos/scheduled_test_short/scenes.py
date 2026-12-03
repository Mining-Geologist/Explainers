from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from itertools import product
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene

from videos.scheduled_test_short.narration import NARRATION

# Exact half-side subdivision of [-1,1]^d.
for d in (2,3):
    centers=list(product((-.5,.5),repeat=d))
    assert len(centers)==2**d
    assert all(sum(all(abs(x-c)<=.5 for x,c in zip(v,p)) for p in centers)==1
               for v in product((-1.,1.),repeat=d))

class PilotScene(CheckedPortraitScene):
    def note(self,s,y=-1.9,col=S.TEAL):
        return at(label(s,27,col,width=3.15),-.12,y)

def square(p,side,col,opacity=.65):
    return Square(side_length=side,stroke_color=col,stroke_width=2,
                  fill_color=col,fill_opacity=opacity).move_to(p)

class S1_Square(PilotScene):
    def construct(self):
        n=NARRATION["S1_Square"]; h=title("How many smaller copies?")
        p=np.array([-.12,.65,0]); outline=square(p,2.4,S.WHITE,0)
        corners=VGroup(*[Dot(p+np.array([x,y,0]),radius=.07,color=S.YELLOW)
                          for x,y in product((-1.2,1.2),repeat=2)]).set_z_index(3)
        positions=[p+np.array([x,y,0]) for x,y in product((-.6,.6),repeat=2)]
        pieces=VGroup(*[square(q,1.2,S.TEAL) for q in positions])
        with self.beat(n[0],"Can three copies work?"):
            self.play(FadeIn(h),Create(outline),FadeIn(corners))
            self.play(FadeIn(pieces[0],scale=.5))
            self.play(Indicate(corners[1]),Indicate(corners[2]),Indicate(corners[3]))
            self.wait(1.5)
        with self.beat(n[1],"Four corners need four copies"):
            self.play(LaggedStart(*[FadeIn(m,shift=.2*UP) for m in pieces[1:]],lag_ratio=.25),run_time=2.4)
            self.play(FadeIn(self.note("4 copies cover everything")))
            self.wait(.8)

# Orthographic isometric projection, original polygon construction.
# Painter ordering uses depth along (1,1,1); visible faces face that vector.
def project(v):
    x,y,z=v
    return np.array([-.12+.65*(x-y),.65+.37*(x+y)-.74*z,0])
def cube_faces(center,side,col):
    c=np.asarray(center); r=side/2
    faces=[]
    for axis in range(3):
        other=[j for j in range(3) if j!=axis]
        verts=[]
        for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            v=c.copy();v[axis]+=r;v[other[0]]+=a*r;v[other[1]]+=b*r
            verts.append(project(v))
        faces.append(Polygon(*verts,stroke_color=S.BG,stroke_width=1.6,
            fill_color=col,fill_opacity=(.62,.82,.98)[axis]))
    return VGroup(*faces)
def wire_cube():
    vs=list(product((-1.,1.),repeat=3))
    return VGroup(*[Line(project(a),project(b),color=S.WHITE,stroke_width=2)
        for i,a in enumerate(vs) for b in vs[i+1:] if sum(x!=y for x,y in zip(a,b))==1])
def pieces3(gap):
    centers=sorted(product((-.5,.5),repeat=3),key=sum)
    return VGroup(*[cube_faces(np.array(c)*(1+gap),1.,S.TEAL) for c in centers])

class S2_Cube(PilotScene):
    def construct(self):
        n=NARRATION["S2_Cube"];h=title("Now in three dimensions")
        wire=wire_cube()
        corners=VGroup(*[Dot(project(v),radius=.055,color=S.YELLOW) for v in product((-1.,1.),repeat=3)])
        with self.beat(n[0],"Eight corners"):
            self.play(FadeIn(h),Create(wire),FadeIn(corners))
            self.play(LaggedStart(*[Indicate(d,scale_factor=1.6) for d in corners],lag_ratio=.15),run_time=2)
            self.wait(1)
        g=pieces3(0)
        with self.beat(n[1],"Eight smaller cubes fit exactly"):
            self.play(FadeOut(corners),FadeOut(wire),FadeIn(g))
            self.play(Transform(g,pieces3(.25)),run_time=2)
            self.wait(1.2)
            self.play(Transform(g,pieces3(0)),run_time=2)
            self.play(FadeIn(self.note("2 × 2 × 2 = 8")))

class S3_Convex(PilotScene):
    def construct(self):
        n=NARRATION["S3_Convex"];h=title("What about other shapes?")
        p=np.array([-.12,.75,0])
        good=Polygon(*[p+np.array([x,y,0]) for x,y in [(-1,-.7),(.8,-.8),(1.25,.1),(.3,1),(-.9,.8)]],
                     color=S.TEAL,fill_color=S.TEAL,fill_opacity=.24)
        bad=Polygon(*[p+np.array([x,y,0]) for x,y in [(-1,-.7),(.8,-.8),(1.25,.1),(.0,-.1),(.3,1),(-.9,.8)]],
                    color=S.BLUE,fill_color=S.BLUE,fill_opacity=.24)
        a=p+np.array([.25,.65,0]);b=p+np.array([.95,.05,0])
        segment=Line(a,b,color=S.YELLOW,stroke_width=4)
        dots=VGroup(Dot(a,color=S.YELLOW),Dot(b,color=S.YELLOW))
        note=self.note("Convex: segment stays inside")
        with self.beat(n[0],"A convex shape has no dents"):
            self.play(FadeIn(h),Create(good),FadeIn(dots),Create(segment),FadeIn(note))
            self.wait(1.2)
            self.play(Transform(good,bad),Transform(note,self.note("A dent can break this rule",col=S.YELLOW)),run_time=2)
            self.wait(1)
        with self.beat(n[1],"Can eight always suffice?"):
            self.play(FadeOut(dots,segment,note),Transform(good,Ellipse(width=2.4,height=1.8,color=S.TEAL,
                fill_color=S.TEAL,fill_opacity=.25).move_to(p)))
            self.play(FadeIn(self.note("Shrink + slide, never rotate")))
            self.wait(1.5)

class S4_Proof(PilotScene):
    def construct(self):
        n=NARRATION["S4_Proof"];h=title("A new mathematical proof")
        date=self.note("November 24, 2026",2.22,S.BLUE)
        stages=VGroup(*[card(t,0,c,27) for t,c in [("Gemini-assisted discovery",S.BLUE),
                       ("Mathematical argument",S.TEAL),("Lean 4 verification",S.YELLOW)]])
        stages.arrange(DOWN,buff=.48).move_to([-.12,.45,0])
        arrows=VGroup(*[Arrow(a.get_bottom(),b.get_top(),buff=.08,color=S.GREY,stroke_width=2)
                        for a,b in zip(stages[:-1],stages[1:])])
        with self.beat(n[0],"A reported machine-checked proof"):
            self.play(FadeIn(h,date,stages[0]))
            for a,b in zip(arrows,stages[1:]):
                self.play(GrowArrow(a),FadeIn(b))
        with self.beat(n[1],"Proof checking is not guessing"):
            self.play(Indicate(stages[2],color=S.YELLOW))
            self.play(FadeIn(self.note("3D result, not all dimensions")))
        with self.beat(n[2],"Eight is the universal bound in 3D"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(pieces3(.2)),FadeIn(title("Eight is enough")))
            self.play(FadeIn(self.note("Hadwiger covering conjecture")))
