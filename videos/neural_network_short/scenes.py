from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from videos.neural_network_short.narration import NARRATION

X=2.; TARGET=4.; LR=.1
def loss(w):return .5*(X*w-TARGET)**2
def grad(w):return X*(X*w-TARGET)
WEIGHTS=[.5]
for _ in range(9):WEIGHTS.append(WEIGHTS[-1]-LR*grad(WEIGHTS[-1]))
assert np.isclose(WEIGHTS[1],1.1)
assert all(loss(a)>loss(b) for a,b in zip(WEIGHTS,WEIGHTS[1:]))

def neuron(p,col=S.TEAL):
    return Circle(radius=.34,color=col,stroke_width=2.5,fill_color=col,fill_opacity=.12).move_to(p)

class S1_Guess(PortraitScene):
    def construct(self):
        n=NARRATION["S1_Guess"];h=title("How does a machine learn?")
        inp=at(label("2",53,S.BLUE,weight="BOLD"),-.12,1.92)
        node=neuron([-.12,.85,0]);w=at(label("× 0.5",28,S.TEAL),-.12,.85)
        out=at(label("1",50,S.YELLOW,weight="BOLD"),-.12,-.32)
        a=Arrow(inp.get_bottom(),node.get_top(),buff=.10,color=S.BLUE)
        b=Arrow(node.get_bottom(),out.get_top(),buff=.1,color=S.YELLOW)
        target=card("Correct answer: 4",-1.38,S.GREEN,28)
        with self.beat(n[0],"Learn to double the input"):
            self.play(FadeIn(h,inp,node),GrowArrow(a),FadeIn(w))
        with self.beat(n[1],"Prediction: 1. Target: 4."):
            self.play(GrowArrow(b),FadeIn(out,target))
            self.play(Indicate(out,color=S.YELLOW))
        with self.beat(n[2],"Loss measures the mistake"):
            self.play(FadeIn(at(eq(r"L=\frac12(1-4)^2=4.5",S.RED),-.12,-2.0)))
            self.play(Indicate(target,color=S.RED))

class S2_Learn(PortraitScene):
    def construct(self):
        n=NARRATION["S2_Learn"];h=title("Walk downhill")
        a=axes([0,4,1],[0,8,2],.65,2.7)
        tx=ticks(a,[0,1,2,3,4]);ty=yticks(a,[0,4,8])
        xs=np.linspace(0,4,140);curve=lineplot(a,xs,loss(xs),S.TEAL,4)
        w=WEIGHTS[0];dot=Dot(a.c2p(w,loss(w)),radius=.08,color=S.YELLOW)
        info=card("Weight: 0.50",-1.52)
        with self.beat(n[0],"Find the bottom of the loss"):
            self.play(FadeIn(h),Create(a),FadeIn(tx,ty),Create(curve),run_time=2)
            self.play(FadeIn(dot,info))
        tangent=Line(a.c2p(.15,loss(w)+grad(w)*(.15-w)),
            a.c2p(.85,loss(w)+grad(w)*(.85-w)),color=S.RED,stroke_width=3)
        with self.beat(n[1],"Move against the slope"):
            self.play(Create(tangent))
            w=WEIGHTS[1]
            self.play(Transform(dot,Dot(a.c2p(w,loss(w)),radius=.08,color=S.YELLOW)),
                Transform(info,card("Weight: 1.10",-1.52)),FadeOut(tangent),run_time=1.8)
            self.play(FadeIn(sub("Prediction: 2.20",-2.13,S.GREEN)))
        with self.beat(n[2],"Gradient descent"):
            pred=next(m for m in self.mobjects if isinstance(m,Text) and m.get_center()[1]<-2 and m.get_center()[1]>-2.5)
            for w in WEIGHTS[2:]:
                self.play(Transform(dot,Dot(a.c2p(w,loss(w)),radius=.08,color=S.YELLOW)),
                    Transform(info,card(f"Weight: {w:.2f}",-1.52)),
                    Transform(pred,sub(f"Prediction: {X*w:.2f}",-2.13,S.GREEN)),run_time=.55)

def net():
    ps=[[[x,1.83,0] for x in [-.82,.58]],[[x,.55,0] for x in [-1.13,-.12,.89]],[[x,-.78,0] for x in [-.72,.48]]]
    nodes=VGroup(*[VGroup(*[Circle(radius=.21,color=S.TEAL if k==1 else S.BLUE if k==0 else S.YELLOW,
        fill_color=S.BG,fill_opacity=1,stroke_width=2).move_to(p) for p in layer]) for k,layer in enumerate(ps)])
    edges=VGroup(*[Line(a,b,color=S.GREY,stroke_width=1.4) for l,r in zip(ps[:-1],ps[1:]) for a in l for b in r])
    nodes.set_z_index(2)
    return edges,nodes

class S3_Network(PortraitScene):
    def construct(self):
        n=NARRATION["S3_Network"];h=title("Scale up the same idea")
        e,nodes=net()
        lossbox=card("Loss",-1.65,S.RED,28)
        with self.beat(n[0],"Many adjustable connections"):
            self.play(FadeIn(h,nodes),Create(e),run_time=2.5)
        with self.beat(n[1],"Forward prediction · backward gradients"):
            self.play(LaggedStart(*[Indicate(layer,color=S.YELLOW) for layer in nodes],lag_ratio=.5),run_time=2)
            self.play(FadeIn(lossbox))
            self.play(e.animate.set_color(S.PURPLE),LaggedStart(*[Indicate(layer,color=S.PURPLE) for layer in reversed(list(nodes))],lag_ratio=.5),run_time=3)
            self.play(e.animate.set_color(S.TEAL),run_time=1.1)
        with self.beat(n[2],"Test on unseen data"):
            self.play(FadeOut(e,nodes,lossbox),FadeIn(card("Many training examples",.95,S.BLUE,29)))
            self.play(FadeIn(card("New test examples",-.15,S.GREEN,29)))
        with self.beat(n[3],"Predict. Measure. Update. Repeat."):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            words=VGroup(*[card(s,0,c,30) for s,c in [("Predict",S.BLUE),("Measure loss",S.RED),("Compute gradients",S.PURPLE),("Update weights",S.TEAL)]])
            words.arrange(DOWN,buff=.19).move_to([-.12,.45,0])
            self.play(LaggedStart(*[FadeIn(m,shift=UP*.1) for m in words],lag_ratio=.18),run_time=2.5)
