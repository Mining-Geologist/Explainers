from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from videos.compound_interest_short.narration import NARRATION

def simple(t):return 1000*(1+.1*np.asarray(t))
def compound(t):return 1000*1.1**np.asarray(t)
assert round(compound(10))==2594 and round(compound(30))==17449

def money(v,x,y,col):
    return at(label(f"${v:,.0f}",34,col,weight="BOLD",width=1.55),x,y)
def stack(t,x,kind,maxval=4500):
    fn=simple if kind=="simple" else compound
    amounts=[1000]+[float(fn(i)-fn(i-1)) for i in range(1,t+1)]
    bottom=-1.42;g=VGroup()
    for i,v in enumerate(amounts):
        h=3.15*v/maxval
        r=Rectangle(width=1.15,height=h,stroke_width=.45,stroke_color=S.BG,
            fill_color=S.BLUE if i==0 else S.YELLOW,fill_opacity=.95)
        g.add(at(r,x,bottom+h/2));bottom+=h
    return g

class S1_FirstYears(PortraitScene):
    def construct(self):
        n=NARRATION["S1_FirstYears"];h=title("Same rate. Different result.")
        a=at(label("Simple",26,S.BLUE),-.97,2.18);b=at(label("Compound",26,S.TEAL),.75,2.18)
        l=money(1000,-.97,1.55,S.BLUE);r=money(1000,.75,1.55,S.TEAL)
        note=card("Start: $1,000 each",-.4,S.YELLOW,29)
        with self.beat(n[0],"Both accounts start equally"):
            self.play(FadeIn(h,a,b,l,r,note))
        with self.beat(n[1],"Year 2: $100 vs. $110"):
            self.play(Transform(l,money(1100,-.97,1.55,S.BLUE)),Transform(r,money(1100,.75,1.55,S.TEAL)),
                Transform(note,card("Year 1: +$100 each",-.4,S.YELLOW,27)),run_time=1.5)
            self.play(Transform(l,money(1200,-.97,1.55,S.BLUE)),Transform(r,money(1210,.75,1.55,S.TEAL)),
                Transform(note,card("Year 2: +$100 / +$110",-.4,S.YELLOW,27)),run_time=1.5)
        with self.beat(n[2],"Interest earns interest"):
            self.play(Indicate(r,color=S.TEAL))
            self.play(FadeIn(at(eq(r"0.10\times1100=110",S.TEAL),-.12,-1.5)))

class S2_Growth(PortraitScene):
    def construct(self):
        n=NARRATION["S2_Growth"];h=title("Watch the interest stack up")
        a=at(label("Simple",25,S.BLUE),-.96,2.45);b=at(label("Compound",25,S.TEAL),.74,2.45)
        l=stack(0,-.96,"simple");r=stack(0,.74,"compound")
        y=card("Year 0",-2.1,S.GREY,25)
        lv=money(1000,-.96,1.95,S.BLUE);rv=money(1000,.74,1.95,S.TEAL)
        with self.beat(n[0],"Same dollar amount each year"):
            self.play(FadeIn(h,a,b,l,r,y,lv,rv))
            for t in range(1,4):
                self.play(Transform(l,stack(t,-.96,"simple")),Transform(lv,money(simple(t),-.96,1.95,S.BLUE)),
                    Transform(r,stack(t,.74,"compound")),Transform(rv,money(compound(t),.74,1.95,S.TEAL)),
                    Transform(y,card(f"Year {t}",-2.1,S.GREY,25)),run_time=.9)
        with self.beat(n[1],"Same percentage of a growing base"):
            for t in range(4,8):
                self.play(Transform(l,stack(t,-.96,"simple")),Transform(r,stack(t,.74,"compound")),
                    Transform(lv,money(simple(t),-.96,1.95,S.BLUE)),Transform(rv,money(compound(t),.74,1.95,S.TEAL)),
                    Transform(y,card(f"Year {t}",-2.1,S.GREY,25)),run_time=.85)
        with self.beat(n[2],"Year 10: $2,000 vs. $2,594"):
            for t in range(8,11):
                self.play(Transform(l,stack(t,-.96,"simple")),Transform(r,stack(t,.74,"compound")),
                    Transform(lv,money(simple(t),-.96,1.95,S.BLUE)),Transform(rv,money(compound(t),.74,1.95,S.TEAL)),
                    Transform(y,card(f"Year {t}",-2.1,S.GREY,25)),run_time=.85)
            self.play(Indicate(rv,color=S.YELLOW))

class S3_Curve(PortraitScene):
    def construct(self):
        n=NARRATION["S3_Curve"];h=title("The power of repetition")
        a=axes([0,30,10],[0,18,6],.85,2.7,w=2.95)
        tx=ticks(a,[0,10,20,30]);ty=yticks(a,[0,6,12,18])
        time=np.arange(31)
        l=lineplot(a,time,simple(time)/1000,S.BLUE,3.2)
        r=lineplot(a,time,compound(time)/1000,S.TEAL,4)
        tag=sub("Balance ($ thousands)",2.4)
        with self.beat(n[0],"Straight line versus growing curve"):
            self.play(FadeIn(h,tag),Create(a),FadeIn(tx,ty))
            self.play(Create(l),Create(r),run_time=3.5)
        f=at(eq(r"B=1000(1.10)^t",S.TEAL,1.1),-.12,-1.22)
        with self.beat(n[1],"Multiply by 1.10 every year"):
            self.play(Write(f))
            self.play(Indicate(r,color=S.TEAL))
        result=card("30 years → $17,449",-1.95,S.YELLOW,30)
        with self.beat(n[2],"A hypothetical constant rate"):
            self.play(FadeIn(result))
            self.play(FadeIn(Dot(a.c2p(30,compound(30)/1000),color=S.YELLOW,radius=.07)))
        with self.beat(n[3],"Growth builds on growth"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Compound interest",.55)),FadeIn(card("Exponential growth",-.45,S.TEAL)))
