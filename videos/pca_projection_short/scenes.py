from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.pca_projection_short.narration import NARRATION

# Symmetric synthetic cloud, with exactly 24:1 principal variances.
t=np.array([-1.35,-1.05,-.76,-.43,.43,.76,1.05,1.35])
q=np.array([.18,-.25,.31,-.12,-.12,.31,-.25,.18])
q=q-q.mean()
q=q-t*np.dot(t,q)/np.dot(t,t)
q=q*np.linalg.norm(t)/(np.sqrt(24)*np.linalg.norm(q))
Z=np.column_stack([t,q])
theta=PI/4
R=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
P=Z@R.T
C=P.T@P/(len(P)-1)
v,U=np.linalg.eigh(C)
assert np.allclose(P.mean(axis=0),0)
assert np.isclose(v[-1]/v.sum(),.96)
assert np.allclose(Z[:,0],P@R[:,0])
O=np.array([-.12,.55,0])
def pos(p):return O+np.array([p[0],p[1],0])
def grid():
    return VGroup(*[Line(pos([i,-1.5]),pos([i,1.5]),color=S.DIM,stroke_width=.7) for i in np.arange(-1.5,1.51,.5)],
                  *[Line(pos([-1.5,i]),pos([1.5,i]),color=S.DIM,stroke_width=.7) for i in np.arange(-1.5,1.51,.5)])
def cloud(p,col=S.BLUE):
    return VGroup(*[Dot(pos(x),radius=.064,color=col) for x in p])
def direction(a):return np.array([np.cos(a),np.sin(a)])
def ruler(a,col=S.YELLOW):
    u=direction(a)
    return Line(pos(-1.5*u),pos(1.5*u),color=col,stroke_width=3)
def shadow(a):
    u=direction(a);return np.outer(P@u,u)
def links(a):
    return VGroup(*[Line(pos(x),pos(y),color=S.GREY,stroke_width=1.2) for x,y in zip(P,shadow(a))])
def share(a):
    u=direction(a);return float(u@C@u/np.trace(C))
def readout(a):return card(f"{100*share(a):.0f}% of variance",-1.65,S.YELLOW,30)

class S1_Question(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Question"];h=title("Can we lose a dimension?")
        g=grid();d=cloud(P+np.array([.12,.18]))
        with self.beat(n[0],"Two measurements per object"):
            self.play(FadeIn(h),Create(g))
            self.play(LaggedStart(*[FadeIn(x,scale=1.8) for x in d],lag_ratio=.12),run_time=2)
        with self.beat(n[1],"Keep only one coordinate?"):
            self.play(Transform(d,cloud(np.column_stack([P[:,0]+.12,np.zeros(len(P))]))),run_time=2)
            self.play(Transform(d,cloud(np.column_stack([np.zeros(len(P)),P[:,1]+.18]))),run_time=2)
            self.play(Transform(d,cloud(P+np.array([.12,.18]))))
        with self.beat(n[2],"What about a diagonal?"):
            l=ruler(theta)
            self.play(Create(l),run_time=2)
            self.wait(1.5)

class S2_Rotate(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Rotate"];h=title("Find the widest shadow")
        g=grid();d=cloud(P+np.array([.12,.18]))
        self.add(h,g,d)
        with self.beat(n[0],"Center the cloud"):
            self.play(Transform(d,cloud(P)),run_time=2)
            self.play(Flash(O,color=S.TEAL))
        a=ValueTracker(-PI/4)
        l=always_redraw(lambda:ruler(a.get_value()))
        s=always_redraw(lambda:cloud(shadow(a.get_value()),S.YELLOW))
        k=always_redraw(lambda:links(a.get_value()))
        with self.beat(n[1],"Project onto a rotating line"):
            self.play(FadeIn(l,k,s))
            self.play(a.animate.set_value(0),run_time=3)
        m=readout(0)
        with self.beat(n[2],"Maximize projected variance"):
            self.play(FadeIn(m))
            self.wait(1.5)
            for angle in [PI/12,PI/6,theta]:
                self.play(a.animate.set_value(angle),Transform(m,readout(angle)),run_time=1.5)
            self.play(Indicate(m,color=S.YELLOW))

class S3_Components(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Components"];h=title("New coordinates")
        g=grid();d=cloud(P);l=ruler(theta);b=ruler(theta+PI/2,S.TEAL)
        self.add(h,g,d,l)
        with self.beat(n[0],"PC1 and PC2 are perpendicular"):
            self.play(Create(b))
            self.play(FadeIn(sub("PC1",2.38,S.YELLOW),sub("PC2",-1.62,S.TEAL)))
        with self.beat(n[1],"Rotate into the new basis"):
            self.play(Rotate(g,-theta,about_point=O),Rotate(d,-theta,about_point=O),Rotate(l,-theta,about_point=O),Rotate(b,-theta,about_point=O),run_time=3)
        with self.beat(n[2],"Variance explained"):
            self.play(FadeOut(*[m for m in list(self.mobjects) if isinstance(m,Text) and -2<m.get_center()[1]<2.6]))
            self.play(FadeIn(card("PC1: 96%",-1.5,S.YELLOW,30)))
            self.play(FadeIn(card("PC2: 4%",-2.1,S.TEAL,28)))

class S4_Compress(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Compress"];h=title("Two dimensions become one")
        g=grid();d=cloud(Z);l=ruler(0);b=ruler(PI/2,S.TEAL)
        self.add(h,g,d,l,b)
        with self.beat(n[0],"Keep PC1, discard PC2"):
            self.play(FadeOut(b,g),Transform(d,cloud(np.column_stack([t,np.zeros(len(t))]),S.YELLOW)),run_time=3)
            self.play(FadeIn(card("96% variance retained",-1.45,S.YELLOW,29)))
        with self.beat(n[1],"Works in higher dimensions"):
            self.play(FadeOut(d,l,*[m for m in list(self.mobjects) if isinstance(m,VGroup) and m.get_center()[1]<-1]))
            bars=VGroup(*[Rectangle(width=w,height=.20,fill_color=S.TEAL if i else S.YELLOW,fill_opacity=.9,stroke_width=0).move_to([-.12,.95-i*.33,0]) for i,w in enumerate([2.8,1.6,.85,.45,.25])])
            self.play(LaggedStart(*[GrowFromCenter(x) for x in bars],lag_ratio=.15))
            self.play(FadeIn(sub("Illustrative variance spectrum",-1.2,S.GREY)))
        with self.beat(n[2],"PCA preserves variance, not everything"):
            self.play(FadeOut(bars,*[m for m in list(self.mobjects) if isinstance(m,Text) and -2<m.get_center()[1]<0]))
            self.play(FadeIn(card("Principal Component Analysis",.55,S.YELLOW,29)))
            self.play(FadeIn(sub("Fewer coordinates. Less complexity.",-.45,S.TEAL)))
