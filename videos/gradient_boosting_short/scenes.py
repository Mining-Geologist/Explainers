from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.gradient_boosting_short.narration import NARRATION

X=np.arange(1.,9.)
Y=np.array([1.,2.,2.,3.,7.,8.,8.,9.])
LR=.5
P=[np.full_like(Y,Y.mean())]; TREES=[]
for _ in range(6):
    residual=Y-P[-1]
    choices=[]
    for i in range(1,len(X)):
        l,r=residual[:i].mean(),residual[i:].mean()
        v=np.r_[np.full(i,l),np.full(len(X)-i,r)]
        choices.append((float(np.sum((residual-v)**2)),i,l,r,v))
    _,i,l,r,v=min(choices,key=lambda x:x[0])
    TREES.append((i,l,r,v))
    P.append(P[-1]+LR*v)
RMSE=[float(np.sqrt(np.mean((Y-p)**2))) for p in P]
assert np.allclose(TREES[0][:3],[4,-3,3])
assert np.all(np.diff(RMSE)<0)
assert abs(RMSE[-1]-.2653907501939516)<1e-9

def plot():
    return axes([0,9,1],[0,10,2],.72,2.75,3.15)
def samples(a):
    return VGroup(*[Dot(a.c2p(x,y),radius=.060,color=S.YELLOW) for x,y in zip(X,Y)])
def step(a,p,col=S.BLUE):
    coords=[a.c2p(.5,p[0])]
    for i,v in enumerate(p):
        coords.append(a.c2p(i+1.5,v))
        if i+1<len(p):coords.append(a.c2p(i+1.5,p[i+1]))
    return VMobject(stroke_color=col,stroke_width=4).set_points_as_corners(coords)
def gaps(a,p):
    return VGroup(*[DashedLine(a.c2p(x,y),a.c2p(x,v),color=S.RED,stroke_width=2.2)
        if abs(y-v)>1e-6 else Dot(a.c2p(x,y),radius=.009,color=S.RED)
        for x,y,v in zip(X,Y,p)])
def footer(k):
    return sub(f"Training RMSE: {RMSE[k]:.2f}",-1.68,S.TEAL)

class S1_Guess(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Guess"]; h=title("Can mistakes teach a model?")
        a=plot();d=samples(a); f=step(a,P[0]);g=gaps(a,P[0])
        with self.beat(n[0],"Eight training samples"):
            self.play(FadeIn(h),Create(a))
            self.play(LaggedStart(*[FadeIn(x,scale=1.5) for x in d],lag_ratio=.11),run_time=2.3)
        with self.beat(n[1],"First guess: the mean"):
            self.play(Create(f),FadeIn(sub("Prediction = 5",-1.02,S.BLUE)),run_time=1.4)
            self.play(LaggedStart(*[Create(x) for x in g],lag_ratio=.07),run_time=2)
        with self.beat(n[2],"Learn from the remaining errors"):
            self.play(Indicate(g,color=S.RED),FadeIn(footer(0)),run_time=1.5)
            self.wait(1.5)

class S2_Repair(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Repair"];h=title("Train a tree on the errors")
        a=axes([0,9,1],[-5,5,2],.85,2.65,3.12)
        r=Y-P[0]
        dots=VGroup(*[Dot(a.c2p(x,v),radius=.06,color=S.RED) for x,v in zip(X,r)])
        cut=DashedLine(a.c2p(4.5,-5),a.c2p(4.5,5),color=S.GREY)
        fit=step(a,TREES[0][3],S.TEAL)
        with self.beat(n[0],"Residual = actual minus prediction"):
            self.play(FadeIn(h),Create(a),FadeIn(dots))
            self.play(Create(cut),Create(fit),run_time=2.2)
        with self.beat(n[1],"Add half the correction"):
            l=at(label("-3",30,S.TEAL),-.95,-.98); rr=at(label("+3",30,S.TEAL),.72,-.98)
            self.play(FadeIn(l,rr))
            self.play(FadeOut(a,dots,cut,fit,l,rr))
            b=plot();p=step(b,P[0]);d=samples(b);g=gaps(b,P[0])
            self.play(Create(b),FadeIn(d),Create(p),FadeIn(g))
            self.play(Transform(p,step(b,P[1])),Transform(g,gaps(b,P[1])),run_time=2.4)
        with self.beat(n[2],"Learning rate = 0.5"):
            self.play(FadeIn(footer(1)),FadeIn(sub("Smaller, controlled steps",-1.05,S.GREY)))

class S3_Repeat(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Repeat"];h=title("Correct, then correct again")
        a=plot();d=samples(a);p=step(a,P[1]);g=gaps(a,P[1])
        f=footer(1);tag=sub("Tree 1",2.32,S.BLUE)
        with self.beat(n[0],"Each tree learns the new errors"):
            self.play(FadeIn(h,tag),Create(a),FadeIn(d,p,g,f))
            self.play(Transform(p,step(a,P[2])),Transform(g,gaps(a,P[2])),
                Transform(f,footer(2)),Transform(tag,sub("Tree 2",2.32,S.BLUE)),run_time=2.4)
        with self.beat(n[1],"Six actual boosting rounds"):
            for k in range(3,7):
                self.play(Transform(p,step(a,P[k])),Transform(g,gaps(a,P[k])),
                    Transform(f,footer(k)),Transform(tag,sub(f"Tree {k}",2.32,S.BLUE)),run_time=1.1)
            self.play(Indicate(f,color=S.TEAL))
        with self.beat(n[2],"Gradient boosting"):
            self.play(FadeOut(a,d,p,g,f,tag))
            self.play(FadeIn(card("Predict",1.20,S.BLUE,34)))
            self.play(FadeIn(card("Learn the errors",.25,S.RED,30)))
            self.play(FadeIn(card("Add a correction",-.70,S.TEAL,30)))
            self.play(FadeIn(sub("Validate on unseen data",-1.85,S.GREY)))
