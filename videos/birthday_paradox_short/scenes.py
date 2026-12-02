from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from videos.birthday_paradox_short.narration import NARRATION
from math import prod

def prob(n):
    return 1-prod((365-k)/365 for k in range(n))

assert abs(prob(23)-.5072972343)<1e-9

def person(p,col=S.BLUE):
    head=Circle(radius=.074,stroke_width=0,fill_color=col,fill_opacity=1).shift(UP*.11)
    body=RoundedRectangle(width=.22,height=.21,corner_radius=.06,stroke_width=0,
        fill_color=col,fill_opacity=1).shift(DOWN*.05)
    return VGroup(head,body).move_to(p)

def room():
    ps=[[-1.42+(i%5)*.65,1.75-(i//5)*.60,0] for i in range(23)]
    return VGroup(*[person(p) for p in ps])

class S1_Room(PortraitScene):
    def construct(self):
        n=NARRATION["S1_Room"]; h=title("Would you take this bet?")
        people=room()
        with self.beat(n[0],"23 people. One shared birthday?"):
            self.play(FadeIn(h),LaggedStart(*[FadeIn(p,shift=UP*.07) for p in people],lag_ratio=.06),run_time=3)
            self.play(FadeIn(card("365 possible days",-1.65,S.YELLOW,29)))
        lines=VGroup(*[Line(people[i].get_center(),people[j].get_center(),color=S.TEAL,
                 stroke_width=.75,stroke_opacity=.25) for i in range(23) for j in range(i)])
        first=VGroup(*[Line(people[0].get_center(),people[j].get_center(),color=S.YELLOW,
                  stroke_width=1.4,stroke_opacity=.8) for j in range(1,23)])
        for p in people:p.set_z_index(2)
        with self.beat(n[1],"Everyone can match everyone"):
            self.play(Indicate(people[0],color=S.YELLOW),Create(first),run_time=2)
            self.play(FadeOut(first),Create(lines),run_time=3)
        with self.beat(n[2],"253 possible pairs"):
            self.play(FadeIn(at(eq(r"\frac{23\cdot22}{2}=253",S.TEAL,1),-.12,-2.18)))
            self.wait(1.2)

def calendar(used):
    g=VGroup()
    for k in range(365):
        r=Square(side_length=.092,stroke_width=.25,stroke_color=S.BG,
             fill_color=S.RED if k in used else S.BLUE,fill_opacity=.85 if k in used else .48)
        r.move_to([-1.58+(k%19)*.145,1.88-(k//19)*.13,0])
        g.add(r)
    return g

class S2_Count(PortraitScene):
    def construct(self):
        n=NARRATION["S2_Count"]; h=title("Count the opposite")
        g=calendar(set()); tag=sub("Available birthdays",2.38)
        f=at(eq(r"365/365",S.TEAL,1),-.12,-1.25)
        with self.beat(n[0],"Assume no birthdays match"):
            self.play(FadeIn(h,tag,g,f))
            for k in [1,2]:
                self.play(Transform(g,calendar(set(range(k)))),
                    Transform(f,at(eq(str(365-k)+r"/365",S.TEAL,1),-.12,-1.25)),run_time=1)
        total=at(eq(r"\frac{365}{365}\cdot\frac{364}{365}\cdots\frac{343}{365}",S.TEAL),-.12,-1.35)
        with self.beat(n[1],"Multiply the conditional chances"):
            self.play(Transform(g,calendar(set(range(22)))),Transform(f,total),run_time=2.4)
            self.play(FadeIn(at(label("22 days already taken",23,S.RED),-.12,-.88)))
        result=card(f"{100*prob(23):.1f}%",.0,S.YELLOW,65)
        with self.beat(n[2],"At least one match"):
            self.play(FadeOut(g,f,tag),*[FadeOut(m) for m in list(self.mobjects) if isinstance(m,Text) and -.99<m.get_center()[1]<-.75],FadeIn(result),run_time=1.8)
            self.play(FadeIn(at(eq(r"1-0.4927=0.5073",S.TEAL),-.12,-1.3)))

class S3_Reveal(PortraitScene):
    def construct(self):
        n=NARRATION["S3_Reveal"]; h=title("The odds rise fast")
        a=axes([0,60,10],[0,1,.25],.65,2.75)
        tx=ticks(a,[0,10,23,50,60]); ty=yticks(a,[0,.5,1])
        xs=np.arange(1,61)
        curve=lineplot(a,xs,[prob(i) for i in xs],S.TEAL,4)
        guide=DashedLine(a.c2p(0,.5),a.c2p(60,.5),color=S.DIM)
        dot=Dot(a.c2p(23,prob(23)),radius=.08,color=S.YELLOW)
        v=card("23 people → 50.7%",-1.6)
        with self.beat(n[0],"50 people → about 97%"):
            self.play(FadeIn(h),Create(a),FadeIn(tx,ty),Create(guide))
            self.play(Create(curve),run_time=3)
            self.play(FadeIn(dot,v),Indicate(dot))
            self.play(Transform(dot,Dot(a.c2p(50,prob(50)),radius=.08,color=S.YELLOW)),
                Transform(v,card(f"50 people → {100*prob(50):.1f}%",-1.6)),run_time=2)
        with self.beat(n[1],"A simplified probability model"):
            self.play(FadeIn(sub("365 equally likely days",2.35)))
        with self.beat(n[2],"More pairs, more chances"):
            self.play(FadeOut(a,tx,ty,curve,guide,dot,v),*[FadeOut(m) for m in list(self.mobjects) if isinstance(m,Text) and m.get_center()[1]>2.0])
            self.play(FadeIn(card("The birthday paradox",.65)),FadeIn(card("Count the pairs.",-.35,S.TEAL)))
