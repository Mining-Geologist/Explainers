from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.kmeans_clustering_short.narration import NARRATION

P=np.array([[1,1],[1.4,2.1],[2,1.4],[2.5,2.4],[1.7,3],[2.8,1.1],
            [5.2,4.8],[5.8,6.0],[6.6,4.9],[6.9,6.4],[5.3,6.8],[7.3,5.5]])
C0=np.array([[1.,1.],[2.,1.]])
def assign(c):return np.argmin(((P[:,None,:]-c[None,:,:])**2).sum(axis=2),axis=1)
def cost(c,a):return float(((P-c[a])**2).sum())
CS=[C0]; AS=[assign(C0)]
for _ in range(8):
    c=np.array([P[AS[-1]==i].mean(axis=0) for i in range(2)])
    a=assign(c);CS.append(c);AS.append(a)
    if np.array_equal(AS[-2],a):break
assert np.all(np.isfinite(CS))
assert np.all(np.diff([cost(c,a) for c,a in zip(CS,AS)])<=1e-9)
assert len(CS)>=3
assert np.array_equal(AS[-1],np.array([0]*6+[1]*6))
COL=[S.BLUE,S.YELLOW]

def ax():return axes([0,8,2],[0,8,2],.72,3.0,3.0)
def dots(a,assigned=None):
    return VGroup(*[Dot(a.c2p(*p),radius=.072,color=S.GREY if assigned is None else COL[assigned[i]]) for i,p in enumerate(P)])
def centers(a,c):
    return VGroup(*[Cross(stroke_color=COL[i],stroke_width=5).scale(.12).move_to(a.c2p(*p)) for i,p in enumerate(c)])
def links(a,c,z):
    return VGroup(*[Line(a.c2p(*p),a.c2p(*c[z[i]]),color=COL[z[i]],stroke_width=1.15,stroke_opacity=.42)
        if np.linalg.norm(p-c[z[i]])>.001 else Dot(a.c2p(*p),radius=.008,color=COL[z[i]]) for i,p in enumerate(P)])
def metric(k):return sub(f"Squared distance: {cost(CS[k],AS[k]):.1f}",-1.65,S.TEAL)

class S1_Puzzle(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Puzzle"];h=title("Find hidden groups")
        a=ax();d=dots(a);c=centers(a,CS[0]);l=links(a,CS[0],AS[0])
        with self.beat(n[0],"No labels, just data"):
            self.play(FadeIn(h),Create(a))
            self.play(LaggedStart(*[FadeIn(x,scale=1.5) for x in d],lag_ratio=.08),run_time=2)
        with self.beat(n[1],"Choose two initial centers"):
            self.play(FadeIn(c),run_time=1.5)
            self.play(Create(l),run_time=1.8)
        with self.beat(n[2],"Assign to nearest center"):
            self.play(Transform(d,dots(a,AS[0])),run_time=2)
            self.play(FadeIn(metric(0)))

class S2_Move(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Move"];h=title("Move the centers")
        a=ax();d=dots(a,AS[0]);c=centers(a,CS[0]);l=links(a,CS[0],AS[0]);m=metric(0)
        self.add(h,a,l,d,c,m)
        with self.beat(n[0],"Move to the mean position"):
            self.play(Transform(c,centers(a,CS[1])),Transform(l,links(a,CS[1],AS[0])),run_time=2.5)
        with self.beat(n[1],"Reassign the points"):
            self.play(Transform(d,dots(a,AS[1])),Transform(l,links(a,CS[1],AS[1])),Transform(m,metric(1)),run_time=2.1)
            self.play(Transform(c,centers(a,CS[2])),Transform(l,links(a,CS[2],AS[1])),run_time=2.2)
        with self.beat(n[2],"Minimize squared distances"):
            self.play(Transform(d,dots(a,AS[2])),Transform(l,links(a,CS[2],AS[2])),Transform(m,metric(2)),run_time=2)
            for k in range(3,len(CS)):
                self.play(Transform(c,centers(a,CS[k])),Transform(l,links(a,CS[k],AS[k])),Transform(d,dots(a,AS[k])),Transform(m,metric(k)),run_time=1)
            self.play(Indicate(m,color=S.TEAL))

class S3_Result(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Result"];h=title("K-means clustering")
        a=ax();d=dots(a,AS[-1]);c=centers(a,CS[-1])
        with self.beat(n[0],"K = number of clusters"):
            self.play(FadeIn(h),Create(a),FadeIn(d,c))
            self.play(FadeIn(card("K = 2",-1.55,S.YELLOW,32)))
        with self.beat(n[1],"Initialization and K matter"):
            self.play(Indicate(c,color=S.WHITE))
            self.play(FadeIn(sub("Different starts can differ",-2.18,S.GREY)))
        with self.beat(n[2],"Assign. Move. Repeat."):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Nearest center",.75,S.BLUE,33)))
            self.play(FadeIn(card("Mean of assigned points",-.30,S.YELLOW,28)))
            self.play(FadeIn(sub("Repeat until stable",-1.46,S.TEAL)))
