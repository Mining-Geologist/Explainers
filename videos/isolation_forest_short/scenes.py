from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.isolation_forest_short.narration import NARRATION
from videos.isolation_forest_short.model import *

SCALE=.66
def xy(p):return np.array([-.12+(p[0]-2.225)*SCALE,.60+(p[1]-1.25)*SCALE,0.])
def region(b,col=S.DIM,opacity=.06):
    x0,x1,y0,y1=b
    return Rectangle(width=(x1-x0)*SCALE,height=(y1-y0)*SCALE,stroke_color=col,stroke_width=1.5,fill_color=col,fill_opacity=opacity).move_to(xy([(x0+x1)/2,(y0+y1)/2]))
def cloud():
    return VGroup(*[Dot(xy(p),radius=.052 if i!=OUT else .071,color=S.BLUE).set_z_index(3) for i,p in enumerate(P)])
def split(e):
    ids,a,cut,b,*_=e;x0,x1,y0,y1=b
    p,q=([cut,y0],[cut,y1]) if a==0 else ([x0,cut],[x1,cut])
    return Line(xy(p),xy(q),color=S.YELLOW,stroke_width=2.6).set_z_index(2)
def highlight(i,col):
    return Circle(radius=.115,color=col,stroke_width=2.4).move_to(xy(P[i])).set_z_index(4)
def selected(e,i):
    return e[6] if i in e[4] else e[7]
def base(scene,heading,subtitle):
    h=title(heading);s=sub(subtitle,2.42);g=region(BOUNDS,S.DIM,0);d=cloud()
    scene.add(h,s,g,d);return h,s,g,d
def tree_icon(x,y,idx):
    p=lambda u,v:np.array([x+u,y+v,0.])
    nodes=[p(0,.27),p(-.19,.05),p(.19,.05),p(-.28,-.18),p(-.10,-.18),p(.10,-.18),p(.28,-.18)]
    edges=VGroup(*[Line(nodes[a],nodes[b],color=S.DIM,stroke_width=2) for a,b in [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)]])
    dots=VGroup(*[Dot(v,radius=.042,color=S.BLUE if i!=2 else S.YELLOW) for i,v in enumerate(nodes)])
    return VGroup(edges,dots)
def avg_bars(k):
    values=DEPTH[:k].mean(axis=0)
    def one(name,v,y,col):
        t=at(label(name,23,col,width=1.55),-.88,y+.22)
        number=at(label(f"{v:.2f}",25,col,width=.78),1.25,y+.22)
        bg=at(RoundedRectangle(width=3.10,height=.22,corner_radius=.06,stroke_width=0,fill_color=S.DIM,fill_opacity=1),-.12,y-.13)
        bar=Rectangle(width=max(.02,3.10*v/9),height=.18,stroke_width=0,fill_color=col,fill_opacity=1).align_to(bg,LEFT).match_y(bg)
        return VGroup(bg,bar,t,number)
    return VGroup(one("Central point",values[NORMAL],-.96,S.BLUE),one("Outlier",values[OUT],-1.88,S.YELLOW))
class S1_Question(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Question"];h=title("Can AI spot an anomaly?");s=sub("26 measurements");g=region(BOUNDS,S.DIM,0);d=cloud()
        with self.beat(n[0],"No labeled anomalies needed"):
            self.play(FadeIn(h),FadeIn(s),Create(g),run_time=.8)
            self.play(LaggedStart(*[FadeIn(x,scale=1.7) for x in d],lag_ratio=.045),run_time=1.8)
            self.wait(1.5)
            ring=highlight(OUT,S.YELLOW)
            self.play(Create(ring),d[OUT].animate.set_color(S.YELLOW),run_time=.8)
        with self.beat(n[1],"Random feature + random split"):
            self.play(Transform(s,sub("Choose x or y, then a threshold")),run_time=.7)
            line=split(TRACE[0]);self.play(Create(line),run_time=1.2)
        with self.beat(n[2],"One cut isolates the outlier"):
            box=region(selected(TRACE[0],OUT),S.YELLOW,.10)
            self.play(FadeIn(box),run_time=.8)
            count=card("Outlier: 1 cut",-1.52,S.YELLOW,35)
            self.play(FadeIn(count),Flash(xy(P[OUT]),color=S.YELLOW,flash_radius=.17,line_length=.10),run_time=.8)
class S2_Partition(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Partition"];h,s,g,d=base(self,"Now isolate a normal point","Follow one branch of the tree")
        d[OUT].set_color(S.YELLOW)
        ring=highlight(NORMAL,S.TEAL);self.add(ring)
        current=region(BOUNDS,S.TEAL,.10)
        counter=card("Cuts: 0",-1.43,S.TEAL,32)
        self.add(current,counter)
        def step(j):
            e=TRACE[j];line=split(e)
            self.play(Create(line),Transform(current,region(selected(e,NORMAL),S.TEAL,.10)),Transform(counter,card(f"Cuts: {j+1}",-1.43,S.TEAL,32)),run_time=.82)
            keep=e[4] if NORMAL in e[4] else e[5]
            self.play(*[d[i].animate.set_opacity(.23) for i in e[0] if i not in keep],run_time=.24)
        with self.beat(n[0],"Each split adds one tree level"):
            for j in range(3):step(j)
        with self.beat(n[1],"Dense points take more cuts"):
            for j in range(3,6):step(j)
            self.play(Transform(counter,card("Normal point: 6 cuts",-1.43,S.BLUE,31)),run_time=.65)
            contrast=sub("Outlier: 1 cut",-2.09,S.YELLOW)
            self.play(FadeIn(contrast),run_time=.65)
class S3_Forest(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Forest"];h=title("One tree can be lucky");s=sub("Different random splits")
        self.add(h,s)
        icon=tree_icon(-.12,.65,0).scale(1.75)
        pair=card(f"Tree 1: {DEPTH[0,NORMAL]} vs {DEPTH[0,OUT]} cuts",-1.18,S.WHITE,28)
        with self.beat(n[0],"Repeat with different trees"):
            self.play(Create(icon),FadeIn(pair),run_time=1.2)
            for j in (1,2,3):
                self.play(Transform(pair,card(f"Tree {j+1}: {DEPTH[j,NORMAL]} vs {DEPTH[j,OUT]} cuts",-1.18,S.WHITE,28)),run_time=1.1)
            self.play(FadeIn(sub("Normal vs outlier",-1.94,S.GREY)),run_time=.6)
        with self.beat(n[1],"Average over a forest"):
            old=[m for m in list(self.mobjects) if m is not h and m is not s and m.get_center()[1]>-2.5]
            self.play(*[FadeOut(m) for m in old],Transform(h,title("Build a forest")),Transform(s,sub("1 of 64 trees")),run_time=.6)
            # Icons are symbolic; numeric bars come from the actual 64 trees.
            icons=VGroup(*[tree_icon(-1.32+.80*c,1.64-.48*r,4*r+c).scale(.78) for r in range(4) for c in range(4)])
            bars=avg_bars(1)
            self.play(FadeIn(icons[0]),FadeIn(bars),run_time=.7)
            for j,k in enumerate((4,8,16,32,64)):
                lo=[1,4,8,12,14][j];hi=[4,8,12,14,16][j]
                self.play(LaggedStart(*[FadeIn(icons[i],scale=.7) for i in range(lo,hi)],lag_ratio=.11),Transform(bars,avg_bars(k)),Transform(s,sub(f"{k} of 64 trees")),run_time=1.15)
class S4_Result(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Result"];h,s,g,d=base(self,"Which point is suspicious?","Mean path length: 64 trees")
        d[OUT].set_color(S.YELLOW);r=highlight(OUT,S.YELLOW);self.add(r)
        a=card(f"Outlier: {MEAN[OUT]:.2f} cuts",-1.25,S.YELLOW,30)
        b=card(f"Central: {MEAN[NORMAL]:.2f} cuts",-1.92,S.BLUE,30)
        with self.beat(n[0],"Shorter path = more suspicious"):
            self.play(FadeIn(a),FadeIn(b),run_time=.85)
            self.play(Flash(xy(P[OUT]),color=S.YELLOW,flash_radius=.17,line_length=.09),run_time=.7)
        with self.beat(n[1],"Rank points by isolation ease"):
            ease=(MEAN.max()-MEAN)/(MEAN.max()-MEAN.min())
            self.play(*[d[i].animate.set_color(interpolate_color(ManimColor(S.BLUE),ManimColor(S.YELLOW),float(ease[i]))) for i in range(len(P))],run_time=1.6)
            self.play(Transform(s,sub("Relative isolation ease")),run_time=.7)
        with self.beat(n[2],"Isolation Forest"):
            self.play(FadeOut(a),FadeOut(b),Transform(h,title("Isolation Forest")),run_time=.7)
            self.play(FadeIn(card("Easy to isolate = unusual",-1.56,S.YELLOW,30)),run_time=.8)
