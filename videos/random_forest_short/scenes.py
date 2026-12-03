from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.random_forest_short.narration import NARRATION

X=np.array([[1,2],[2,1],[2,4],[3,3],[4,6],[5,5],[6,4],[7,7]],float)
Y=np.array([0,0,0,0,1,1,1,1]);Q=np.array([5.,4.])
BOOT=[[0,1,1,2,4,5,6,7],[0,2,3,3,4,4,5,7],[1,2,3,4,5,6,6,7]]
FEATURE=[0,1,0]
def gini(y):
    p=y.mean();return 2*p*(1-p)
def fit(b,f):
    xx,yy=X[b,f],Y[b];v=np.unique(xx)
    options=[]
    for c in (v[:-1]+v[1:])/2:
        l,r=yy[xx<=c],yy[xx>c]
        score=(len(l)*gini(l)+len(r)*gini(r))/len(b)
        options.append((score,c,int(l.mean()>=.5),int(r.mean()>=.5)))
    _,c,l,r=min(options,key=lambda x:x[0])
    return f,c,l,r
TREES=[fit(b,f) for b,f in zip(BOOT,FEATURE)]
VOTES=[l if Q[f]<=c else r for f,c,l,r in TREES]
assert VOTES==[1,0,1]
assert np.allclose([t[1] for t in TREES],[3,4.5,3.5])
C=[S.BLUE,S.YELLOW]

def plot():
    return axes([0,8,2],[0,8,2],.72,2.82,2.82)
def pts(a):
    return VGroup(*[Dot(a.c2p(*p),radius=.076,color=C[y]) for p,y in zip(X,Y)])
def target(a):
    return Square(side_length=.16,color=S.WHITE,stroke_width=3).move_to(a.c2p(*Q))
def split(a,f,c):
    return DashedLine(a.c2p(c,0),a.c2p(c,8),color=S.TEAL,stroke_width=3) if f==0 else DashedLine(a.c2p(0,c),a.c2p(8,c),color=S.TEAL,stroke_width=3)
def bootrow(k):
    g=VGroup(*[Circle(radius=.13,stroke_color=C[Y[i]],stroke_width=2,fill_color=C[Y[i]],fill_opacity=.5)
        for i in BOOT[k]]).arrange(RIGHT,buff=.11)
    return at(g,-.12,-1.24)
def tree_icon(x,y,col):
    points=[[x,y+.33,0],[x-.28,y-.12,0],[x+.28,y-.12,0]]
    edges=VGroup(*[Line(points[0],p,color=S.GREY,stroke_width=2) for p in points[1:]])
    nodes=VGroup(Dot(points[0],radius=.09,color=S.TEAL),Dot(points[1],radius=.1,color=S.BLUE),Dot(points[2],radius=.1,color=S.YELLOW))
    return VGroup(edges,nodes)

class S1_OneTree(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_OneTree"];h=title("Why grow a whole forest?")
        a=plot();d=pts(a);q=target(a);s=split(a,0,3.5)
        with self.beat(n[0],"A tree separates two classes"):
            self.play(FadeIn(h),Create(a),FadeIn(d),Create(s),run_time=2)
        with self.beat(n[1],"Classify the white sample"):
            self.play(FadeIn(q),Indicate(q,color=S.WHITE))
            self.play(Transform(s,split(a,1,4.5)),run_time=1.8)
            self.wait(1.5)
        with self.beat(n[2],"Ask more than one tree"):
            self.play(FadeOut(a,d,q,s))
            self.play(LaggedStart(*[FadeIn(tree_icon(x,.65,S.TEAL),shift=UP*.15) for x in [-1.24,-.12,1]],lag_ratio=.3),run_time=2.4)
            self.play(FadeIn(sub("Many different decision rules",-1.12,S.GREY)))

class S2_Grow(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Grow"];h=title("Give each tree different data")
        a=plot();d=pts(a);q=target(a);b=bootrow(0)
        f,c,_,_=TREES[0];line=split(a,f,c)
        tag=sub("Tree 1: horizontal feature",2.37,S.TEAL)
        with self.beat(n[0],"Resample with replacement"):
            self.play(FadeIn(h,tag),Create(a),FadeIn(d,q))
            self.play(LaggedStart(*[FadeIn(m,scale=1.3) for m in b],lag_ratio=.10),run_time=2.2)
            self.play(Create(line))
        with self.beat(n[1],"Random feature selection"):
            f,c,_,_=TREES[1]
            self.play(Transform(b,bootrow(1)),Transform(line,split(a,f,c)),Transform(tag,sub("Tree 2: vertical feature",2.37,S.TEAL)),run_time=2.1)
        with self.beat(n[2],"Three actual fitted splits"):
            f,c,_,_=TREES[2]
            self.play(Transform(b,bootrow(2)),Transform(line,split(a,f,c)),Transform(tag,sub("Tree 3: horizontal feature",2.37,S.TEAL)),run_time=2.1)
            self.play(Indicate(q,color=S.WHITE))
            self.play(FadeIn(sub("Each resample has eight draws",-1.92,S.GREY)))

class S3_Vote(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Vote"];h=title("Let the trees vote")
        trees=VGroup(*[tree_icon(x,1.43,S.TEAL) for x in [-1.24,-.12,1]])
        votes=VGroup(*[Dot([x,.36,0],radius=.20,color=C[v]) for x,v in zip([-1.24,-.12,1],VOTES)])
        with self.beat(n[0],"Two votes for gold"):
            self.play(FadeIn(h,trees))
            self.play(LaggedStart(*[FadeIn(v,scale=.6) for v in votes],lag_ratio=.35),run_time=2.1)
            self.play(FadeIn(card("Gold wins 2 to 1",-.83,S.YELLOW,32)))
        with self.beat(n[1],"Aggregate independent predictions"):
            self.play(Indicate(votes,color=S.TEAL))
            self.play(FadeIn(sub("Regression: average predictions",-1.84,S.GREY)))
        with self.beat(n[2],"Random forest"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Different trees",1.1,S.BLUE,32)))
            self.play(FadeIn(card("Independent training",.10,S.TEAL,29)))
            self.play(FadeIn(card("Combine their answers",-.90,S.YELLOW,27)))
