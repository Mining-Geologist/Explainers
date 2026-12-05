from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.logistic_regression_short.narration import NARRATION
def prob(x): return 1/(1+np.exp(-(x-3)))
assert np.allclose([prob(1),prob(3),prob(5)],[.119202922,.5,.880797078])
def plot():
    a=axes([0,6,1],[-.4,1.4,.2],.45,3.15,2.65)
    a.shift(RIGHT*.12)
    return a,VGroup(ticks(a,[1,3,5],-.4),yticks(a,[0,.5,1]))
def curve(a):
    return lineplot(a,np.linspace(0,6,120),prob(np.linspace(0,6,120)),S.YELLOW,4)
def dots(a):
    return VGroup(*[Dot(a.c2p(x,y),radius=.075,color=S.BLUE if y==0 else S.YELLOW) for x,y in [(0.5,0),(1.4,0),(2.4,0),(3.6,1),(4.6,1),(5.5,1)]])
def base(scene,heading):
    a,t=plot();scene.add(title(heading),a,t,sub("Study hours",-1.57),sub("Probability of passing",2.38))
    return a
class S1_Problem(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Problem"];a=base(self,"Predict a pass?")
        d=dots(a)
        with self.beat(n[0],"Blue = fail   Gold = pass"):
            self.play(LaggedStart(*[FadeIn(p,scale=1.5) for p in d],lag_ratio=.15),run_time=2)
        with self.beat(n[1],"Probabilities must stay in [0, 1]"):
            l=Line(a.c2p(0,-.25),a.c2p(6,1.25),color=S.RED,stroke_width=4)
            self.play(Create(l),run_time=1.5)
            self.play(Indicate(l,color=S.RED),run_time=.8)
            self.wait(1.8)
class S2_Curve(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Curve"];a=base(self,"Bend the prediction")
        l=Line(a.c2p(0,-.25),a.c2p(6,1.25),color=S.RED,stroke_width=4)
        self.add(l,dots(a))
        with self.beat(n[0],"Score = hours − 3"):
            f=at(eq(r"z=x-3",S.TEAL,.85),-.12,-2.05)
            self.play(Write(f),run_time=1)
        with self.beat(n[1],"The sigmoid"):
            self.play(ReplacementTransform(l,curve(a)),run_time=2.5)
            self.play(FadeOut(f),FadeIn(at(eq(r"p=\frac{1}{1+e^{-z}}",S.YELLOW,.75),-.12,-2.05)),run_time=1)
class S3_Predict(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Predict"];a=base(self,"Read the probability")
        self.add(curve(a))
        def marker(x):
            p=a.c2p(x,prob(x))
            return VGroup(DashedLine(a.c2p(x,-.4),p,color=S.TEAL),Dot(p,radius=.085,color=S.TEAL))
        m=marker(1);v=card("1 hour: 12%",-2.05,S.TEAL,30)
        with self.beat(n[0],"More hours, higher probability"):
            self.play(Create(m),FadeIn(v),run_time=1.2)
            self.play(Transform(m,marker(5)),Transform(v,card("5 hours: 88%",-2.05,S.TEAL,30)),run_time=2.5)
        with self.beat(n[1],"Choose a decision threshold"):
            self.play(FadeOut(m),FadeOut(v),run_time=.5)
            threshold=DashedLine(a.c2p(0,.5),a.c2p(6,.5),color=S.WHITE)
            self.play(Create(threshold),FadeIn(card("50% threshold",-2.05,S.WHITE,30)),run_time=1.2)
            self.play(FadeIn(Dot(a.c2p(3,.5),radius=.08,color=S.WHITE)),run_time=.6)
class S4_Learn(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Learn"];h=title("Learn the coefficients")
        a=axes([0,1,.2],[0,5,1],.5,2.6,2.7)
        t=VGroup(ticks(a,[0,.5,1]),yticks(a,[1,3,5]))
        c=lineplot(a,np.linspace(.01,1,100),-np.log(np.linspace(.01,1,100)),S.RED,4)
        with self.beat(n[0],"Log loss for a true pass"):
            self.play(FadeIn(h),Create(a),FadeIn(t),run_time=1)
            self.play(Create(c),FadeIn(sub("Predicted probability",-1.25)),run_time=1.4)
            self.play(FadeIn(at(eq(r"-\log(p)",S.RED,.85),-.12,-1.95)),run_time=.7)
        with self.beat(n[1],"Logistic regression"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5],run_time=.6)
            self.play(FadeIn(title("Logistic regression")),FadeIn(card("Linear score",1.35,S.TEAL,35)),run_time=.7)
            self.play(GrowArrow(Arrow([-.12,.98,0],[-.12,.38,0],buff=.08,color=S.WHITE)),FadeIn(card("Sigmoid",.0,S.YELLOW,35)),run_time=.8)
            self.play(GrowArrow(Arrow([-.12,-.37,0],[-.12,-.97,0],buff=.08,color=S.WHITE)),FadeIn(card("Probability",-1.35,S.TEAL,35)),run_time=.8)
