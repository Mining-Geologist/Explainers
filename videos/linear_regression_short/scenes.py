from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.linear_regression_short.narration import NARRATION

X=np.array([1.,2.,3.,4.,5.])
Y=np.array([25.,25.,40.,45.,65.])
M,B=np.linalg.lstsq(np.column_stack((X,np.ones(5))),Y,rcond=None)[0]
def loss(m,b):return float(np.sum((Y-m*X-b)**2))
assert np.allclose([M,B],[10,10])
assert np.allclose([loss(0,40),loss(5,25),loss(M,B)],[1100,350,100])

def plot():
    a=axes([0,6,1],[0,80,20],.55,2.9,2.65)
    # Place labels manually, well inside portrait safe area.
    a.shift(RIGHT*.12)
    xt=ticks(a,[1,2,3,4,5])
    yt=yticks(a,[20,40,60,80])
    return a,VGroup(xt,yt),sub("Practice hours",-1.40,S.GREY),sub("Exam score",2.35,S.GREY)
def data(a):return VGroup(*[Dot(a.c2p(x,y),radius=.065,color=S.BLUE) for x,y in zip(X,Y)])
def fit(a,m):
    return Line(a.c2p(0,40-3*m),a.c2p(6,40+3*m),color=S.YELLOW,stroke_width=4)
def errors(a,m):
    return VGroup(*[Line(a.c2p(x,40+m*(x-3)),a.c2p(x,y),color=S.RED,stroke_width=3)
        if abs(y-(40+m*(x-3)))>.001 else Dot(a.c2p(x,y),radius=.012,color=S.RED) for x,y in zip(X,Y)])
def metric(m):
    return card(f"Squared error: {loss(m,40-3*m):.0f}",-2.02,S.TEAL,29)
def setup(scene,heading,m=None):
    a,t,x,y=plot();d=data(a);h=title(heading)
    scene.add(h,a,t,x,y,d)
    if m is None:return a,d
    l=fit(a,m);e=errors(a,m);v=metric(m)
    scene.add(l,e,v)
    return a,d,l,e,v

class S1_Question(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Question"]
        a,t,x,y=plot();d=data(a);h=title("Predict with a line")
        with self.beat(n[0],"Five illustrative observations"):
            self.play(FadeIn(h),Create(a),FadeIn(t,x,y),run_time=1.1)
            self.play(LaggedStart(*[FadeIn(p,scale=1.6) for p in d],lag_ratio=.18),run_time=1.8)
        with self.beat(n[1],"Can we improve the prediction?"):
            self.play(Create(fit(a,0)),run_time=1.2)
            self.play(FadeIn(metric(0)),run_time=.7)
            self.wait(1.8)

class S2_Errors(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Errors"]
        a,d,l,e,v=setup(self,"Measure the mistakes",0)
        self.remove(e,v)
        with self.beat(n[0],"Residual = observed − predicted"):
            self.play(LaggedStart(*[Create(p) for p in e],lag_ratio=.15),run_time=1.8)
        with self.beat(n[1],"Square before adding"):
            self.play(Indicate(e[0],color=S.RED),Indicate(e[-1],color=S.RED),run_time=1)
            f=at(eq(r"\sum_i(y_i-\hat y_i)^2",S.TEAL,.72),-.12,-1.99)
            self.play(Write(f),run_time=1.2)
        with self.beat(n[2],"Smaller error is better"):
            self.play(FadeOut(f),FadeIn(v),run_time=.7)
            self.wait(1.8)

class S3_Fit(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Fit"]
        a,d,l,e,v=setup(self,"Find the best fit",0)
        with self.beat(n[0],"Tilt the line"):
            self.play(Transform(l,fit(a,5)),Transform(e,errors(a,5)),Transform(v,metric(5)),run_time=2.5)
        with self.beat(n[1],"Minimum squared error = 100"):
            self.play(Transform(l,fit(a,10)),Transform(e,errors(a,10)),Transform(v,metric(10)),run_time=2.5)
            self.play(Indicate(v,color=S.TEAL),run_time=.7)
        with self.beat(n[2],"Ordinary least squares"):
            self.play(FadeOut(v),FadeIn(at(eq(r"\hat y=10x+10",S.YELLOW,.9),-.12,-2.02)),run_time=1)

class S4_Predict(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Predict"]
        a,d,l,e,v=setup(self,"Make a prediction",10)
        self.remove(e,v)
        p=a.c2p(3.5,45)
        guides=VGroup(DashedLine(a.c2p(3.5,0),p,color=S.TEAL),DashedLine(p,a.c2p(0,45),color=S.TEAL))
        dot=Dot(p,radius=.085,color=S.TEAL)
        result=card("3.5 hours → 45 points",-2.02,S.TEAL,29)
        with self.beat(n[0],"A prediction, not a guarantee"):
            self.play(Create(guides),FadeIn(dot),run_time=1.5)
            self.play(FadeIn(result),run_time=.8)
        with self.beat(n[1],"Correlation is not causation"):
            self.play(Indicate(d,color=S.BLUE),run_time=1.1)
        with self.beat(n[2],"Linear regression"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5],run_time=.6)
            self.play(FadeIn(title("Linear regression")),FadeIn(card("Data → best fit",.7,S.YELLOW,36)),run_time=.8)
            self.play(FadeIn(card("Best fit → prediction",-.55,S.TEAL,33)),run_time=.8)
