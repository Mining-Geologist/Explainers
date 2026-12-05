from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.dbscan_clustering_short.narration import NARRATION
from videos.dbscan_clustering_short.model import *

COL=[S.BLUE,S.YELLOW]
SCALE=.94
def xy(p):return np.array([-.12+(p[0]-.38)*SCALE,.55+(p[1]-.30)*SCALE,0.])
def dot(i,c=S.GREY):return Dot(xy(P[i]),radius=.065,color=c).set_z_index(3)
def cloud(z=None):
    return VGroup(*[dot(i,S.GREY if z is None or z[i]<0 else COL[int(z[i])]) for i in range(len(P))])
def grid():
    return VGroup(*[Line(xy([x,-.95]),xy([x,1.75]),color=S.DIM,stroke_width=.7,stroke_opacity=.65) for x in np.arange(-1.4,2.11,.4)],
                  *[Line(xy([-1.4,y]),xy([2.1,y]),color=S.DIM,stroke_width=.7,stroke_opacity=.65) for y in np.arange(-.95,1.76,.4)])
def setup(scene,heading,subtitle,z=None):
    h=title(heading);s=sub(subtitle,2.42,S.GREY);g=grid();d=cloud(z)
    scene.add(h,s,g,d);return h,s,g,d
def cent(c):
    return VGroup(*[VGroup(Line(LEFT*.10,RIGHT*.10,color=COL[j],stroke_width=5),Line(DOWN*.10,UP*.10,color=COL[j],stroke_width=5)).move_to(xy(p)).set_z_index(4) for j,p in enumerate(c)])
def radius(i,eps=EPS,col=S.TEAL):
    return Circle(radius=eps*SCALE,color=col,stroke_width=2.8,fill_color=col,fill_opacity=.09).move_to(xy(P[i])).set_z_index(2)
def boundary(c):
    a,b=c;m=(a+b)/2;v=b-a;d=np.array([-v[1],v[0]])/np.linalg.norm(v)
    # Clip the perpendicular bisector to the plot box.
    ts=[]
    for k,lo,hi in [(0,-1.4,2.1),(1,-.95,1.75)]:
        if abs(d[k])>1e-9:
            for v0 in (lo,hi):
                t=(v0-m[k])/d[k];p=m+t*d
                if -1.4001<=p[0]<=2.1001 and -.9501<=p[1]<=1.7501:ts.append(t)
    return DashedLine(xy(m+min(ts)*d),xy(m+max(ts)*d),color=S.WHITE,stroke_width=2).set_z_index(2)
def glow(i,col):
    return Circle(radius=.095,color=col,stroke_width=2.5).move_to(xy(P[i])).set_z_index(4)

class S1_Challenge(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Challenge"];h=title("Can AI find these shapes?");s=sub("Unlabeled data",2.42,S.GREY);g=grid();d=cloud()
        with self.beat(n[0],"Two curves hiding in data"):
            self.play(FadeIn(h),FadeIn(s),Create(g),run_time=1)
            self.play(LaggedStart(*[FadeIn(x,scale=1.8) for x in d],lag_ratio=.035),run_time=2)
        c=cent(KSTEPS[0][0]);cut=boundary(KSTEPS[0][0])
        with self.beat(n[1],"K-means: nearest center"):
            self.play(FadeIn(c),Create(cut),Transform(d,cloud(KSTEPS[0][1])),run_time=1.1)
            for cc,zz in KSTEPS[1:]:
                self.play(Transform(c,cent(cc)),Transform(cut,boundary(cc)),Transform(d,cloud(zz)),run_time=.65)
            msg=card("Both curves get split",-1.62,S.RED,30)
            self.play(FadeIn(msg),run_time=.7)
        with self.beat(n[2],"Try density instead"):
            self.play(FadeOut(c),FadeOut(cut),FadeOut(msg),Transform(d,cloud()),Transform(h,title("What about neighbors?")),run_time=1.2)
            self.play(Create(radius(7)),run_time=.8)

class S2_Density(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Density"];h,s,g,d=setup(self,"Count the neighbors","Radius = epsilon")
        r=radius(7);self.add(r)
        rings=VGroup(*[glow(j,S.TEAL) for j in NEIGHBORS[7]])
        with self.beat(n[0],"Include the center point"):
            self.play(LaggedStart(*[Create(x) for x in rings],lag_ratio=.2),run_time=1.2)
            count=card(f"{len(NEIGHBORS[7])} points inside",-1.60,S.TEAL,32)
            self.play(FadeIn(count),run_time=.7)
        with self.beat(n[1],"Minimum points = 3"):
            self.play(Transform(count,card("CORE: 3 or more",-1.60,S.TEAL,32)),run_time=.7)
            self.play(FadeOut(rings),Transform(r,radius(0)),run_time=1.6)
            rings=VGroup(*[glow(j,S.YELLOW) for j in NEIGHBORS[0]])
            self.play(Create(rings),Transform(count,card("Only 2 points",-1.60,S.YELLOW,32)),run_time=1)
        with self.beat(n[2],"Border joins; noise stays out"):
            link=Line(xy(P[0]),xy(P[1]),color=S.YELLOW,stroke_width=4).set_z_index(2)
            self.play(Create(link),Transform(count,card("BORDER: near a core",-1.60,S.YELLOW,30)),run_time=.9)
            self.play(FadeOut(link),FadeOut(rings),Transform(r,radius(30,col=S.RED)),run_time=1.3)
            self.play(Transform(count,card("NOISE: no core nearby",-1.60,S.RED,30)),run_time=.8)
            self.play(Flash(xy(P[30]),color=S.RED,flash_radius=.13,line_length=.08),run_time=.65)

class S3_Expand(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Expand"];h,s,g,d=setup(self,"Grow the clusters","Follow connected core points")
        def grow(k):
            events=[x for x in EVENTS if x[0]==k]
            first=events[0][1]
            ring=radius(first,col=COL[k]);self.play(Create(ring),d[first].animate.set_color(COL[k]),run_time=.55)
            for _,i,added in events:
                self.play(Transform(ring,radius(i,col=COL[k])),*[d[j].animate.set_color(COL[k]) for j in added],run_time=.40,rate_func=smooth)
            self.play(FadeOut(ring),run_time=.35)
        with self.beat(n[0],"Expand from core to core"):
            count=card("Cluster 1",-1.60,S.BLUE,35)
            self.play(FadeIn(count),run_time=.5);grow(0)
        with self.beat(n[1],"Find the next dense region"):
            self.play(Transform(count,card("Cluster 2",-1.60,S.YELLOW,35)),run_time=.5);grow(1)
            self.play(Transform(count,card("2 clusters found",-1.60,S.TEAL,32)),run_time=.6)

class S4_Result(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Result"];h,s,g,d=setup(self,"DBSCAN","Density-based clustering",Z)
        with self.beat(n[0],"No need to choose K"):
            outliers=VGroup(*[glow(i,S.RED) for i in np.flatnonzero(Z==-1)])
            self.play(LaggedStart(*[Create(x) for x in outliers],lag_ratio=.2),run_time=1)
            count=card("2 clusters + 3 noise points",-1.60,S.TEAL,30)
            self.play(FadeIn(count),run_time=.75)
            self.play(Indicate(count,color=S.TEAL,scale_factor=1.04),run_time=.8)
        with self.beat(n[1],"Epsilon controls connectivity"):
            self.play(FadeOut(outliers),Transform(s,sub("Epsilon = 0.12",2.42,S.GREY)),Transform(d,cloud(SMALL)),Transform(count,card("Too small: all noise",-1.60,S.RED,30)),run_time=1.3)
            r=radius(7,.12,S.RED);self.play(Create(r),run_time=.5)
            self.play(Transform(r,radius(7,.55,S.YELLOW)),Transform(s,sub("Epsilon = 0.55",2.42,S.GREY)),Transform(d,cloud(LARGE)),Transform(count,card("Too large: curves merge",-1.60,S.YELLOW,30)),run_time=1.5)
            self.play(Transform(r,radius(7,EPS)),Transform(s,sub("Epsilon = 0.26",2.42,S.GREY)),Transform(d,cloud(Z)),Transform(count,card("Find density, not centers",-1.60,S.TEAL,30)),run_time=1.5)
            self.play(FadeOut(r),run_time=.4)
