from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from videos.black_hole_time_short.narration import NARRATION

def rate(r):return np.sqrt(1-1/np.asarray(r))
assert np.isclose(rate(1.1),.3015113446)
def clock(p,color=S.TEAL,r=.48):
    face=Circle(radius=r,stroke_color=color,stroke_width=3,fill_color=S.BG,fill_opacity=1).move_to(p)
    marks=VGroup(*[Line(face.get_center()+r*.82*np.array([np.sin(t),np.cos(t),0]),
                         face.get_center()+r*.94*np.array([np.sin(t),np.cos(t),0]),
                         color=color,stroke_width=1.6) for t in np.linspace(0,TAU,12,endpoint=False)])
    return VGroup(face,marks)
def hand(p,t,r=.39,col=S.WHITE):
    return Line(p,p+r*np.array([np.sin(TAU*t/10),np.cos(TAU*t/10),0]),color=col,stroke_width=3)
def hole(p,r=.56):
    rings=VGroup(*[Circle(radius=r+v,stroke_color=S.ORANGE,stroke_width=3,
        stroke_opacity=.36*(1-v/.35)).move_to(p) for v in np.linspace(0,.3,5)])
    disk=Circle(radius=r,color=S.YELLOW,stroke_width=2,fill_color="#000000",fill_opacity=1).move_to(p)
    return VGroup(rings,disk)

class S1_Clocks(PortraitScene):
    def construct(self):
        n=NARRATION["S1_Clocks"];h=title("Can gravity slow time?")
        bh=hole(np.array([-.12,.6,0]))
        p1=np.array([-1.05,-.75,0]);p2=np.array([.88,1.75,0])
        c1=clock(p1,S.YELLOW);c2=clock(p2,S.BLUE)
        l1=at(label("Near",24,S.YELLOW),p1[0],-1.45);l2=at(label("Far away",24,S.BLUE),p2[0],2.43)
        t=ValueTracker(0)
        a=always_redraw(lambda:hand(p1,t.get_value()*.3015,col=S.YELLOW))
        b=always_redraw(lambda:hand(p2,t.get_value(),col=S.BLUE))
        with self.beat(n[0],"Two identical clocks"):
            self.play(FadeIn(h,bh,c1,c2,l1,l2,a,b),run_time=2)
            self.wait(1)
        with self.beat(n[1],"Compare their elapsed time"):
            self.play(t.animate.set_value(10),run_time=6,rate_func=linear)
            self.play(FadeIn(at(label("3.0 s",31,S.YELLOW),p1[0],-2.03)),
                FadeIn(at(label("10 s",31,S.BLUE),p2[0],1.03)))
        with self.beat(n[2],"Neither clock is broken"):
            self.play(Indicate(c1,color=S.YELLOW),Indicate(c2,color=S.BLUE))
            self.play(FadeIn(sub("Gravitational time dilation",-2.35,S.TEAL)))

class S2_Gravity(PortraitScene):
    def construct(self):
        n=NARRATION["S2_Gravity"];h=title("Closer means a bigger effect")
        a=axes([1,5,1],[0,1,.25],.65,2.6)
        tx=ticks(a,[1,2,3,4,5]);ty=yticks(a,[0,.5,1],1)
        xs=np.linspace(1,5,200)
        cv=lineplot(a,xs,rate(xs),S.TEAL,4)
        v=Dot(a.c2p(4,rate(4)),radius=.07,color=S.YELLOW)
        info=card("4 radii → 87%",-1.52)
        tag=sub("Clock rate vs. distant clock",2.28)
        with self.beat(n[0],"Event horizon at radius 1"):
            self.play(FadeIn(h,tag),Create(a),FadeIn(tx,ty))
            self.play(Create(cv),run_time=2.4)
        with self.beat(n[1],"The rate drops near the horizon"):
            self.play(FadeIn(v,info))
            for r in [2,1.1]:
                self.play(Transform(v,Dot(a.c2p(r,rate(r)),radius=.07,color=S.YELLOW)),
                    Transform(info,card(f"{r:g} radii → {100*rate(r):.0f}%",-1.52)),run_time=2)
        with self.beat(n[2],"Stationary clocks outside the horizon"):
            self.play(Transform(info,at(eq(r"\frac{d\tau}{dt}=\sqrt{1-\frac{r_s}{r}}",S.YELLOW,1),-.12,-1.55)))
            self.play(FadeIn(sub("Nonrotating black hole",-.98,S.GREY)))

class S3_Compare(PortraitScene):
    def construct(self):
        n=NARRATION["S3_Compare"];h=title("Ten seconds. Two answers.")
        top=at(label("Distant clock",25,S.BLUE),-.12,2.1)
        bot=at(label("Near clock (1.1 horizon radii)",25,S.YELLOW),-.12,.05)
        p1=np.array([-.12,1.16,0]);p2=np.array([-.12,-.86,0])
        a=clock(p1,S.BLUE,.58);b=clock(p2,S.YELLOW,.58)
        t=ValueTracker(0)
        u=always_redraw(lambda:hand(p1,t.get_value(),.48,S.BLUE))
        v=always_redraw(lambda:hand(p2,t.get_value()*rate(1.1),.48,S.YELLOW))
        with self.beat(n[0],"10 s far away ≈ 3 s nearby"):
            self.play(FadeIn(h,top,bot,a,b,u,v))
            self.play(t.animate.set_value(10),run_time=5,rate_func=linear)
            self.play(FadeIn(at(label("10.0 s",28,S.BLUE),.98,1.16)),
                FadeIn(at(label("3.0 s",28,S.YELLOW),.98,-.86)))
        with self.beat(n[1],"A falling observer does not freeze"):
            self.play(FadeOut(top,bot,a,b,u,v),*[FadeOut(m) for m in list(self.mobjects) if isinstance(m,Text) and -2<m.get_center()[1]<2])
            p=np.array([-.12,.55,0]);g=hole(p,.65)
            falling=Dot(p+UP*1.3,color=S.TEAL,radius=.085)
            self.play(FadeIn(g,falling))
            self.play(falling.animate.move_to(p+DOWN*.32),run_time=2.3)
            self.play(FadeIn(card("No stationary clock at the horizon",-1.4,S.YELLOW,24)))
        with self.beat(n[2],"Gravity changes elapsed time"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Gravitational time dilation",.35,S.TEAL,30)))
