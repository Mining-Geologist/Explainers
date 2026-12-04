from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.monty_hall_short.narration import NARRATION
from fractions import Fraction

def outcomes(n):
    stay=switch=Fraction(0)
    for prize in range(n):
        alternatives=[i for i in range(1,n) if i==prize] if prize else list(range(1,n))
        for remaining in alternatives:
            weight=Fraction(1,n*len(alternatives))
            stay+=weight*(prize==0)
            switch+=weight*(prize==remaining)
    return stay,switch
assert outcomes(3)==(Fraction(1,3),Fraction(2,3))
assert outcomes(100)==(Fraction(1,100),Fraction(99,100))

def door(i,x,y,w=.88,h=1.12,chosen=False):
    col=S.YELLOW if chosen else S.BLUE
    r=RoundedRectangle(width=w,height=h,corner_radius=.055,stroke_color=col,stroke_width=2,fill_color=S.DIM,fill_opacity=1).move_to([x,y,0])
    knob=Dot([x+w*.34,y-.08,0],radius=.035,color=col)
    t=at(label(str(i),30,col,width=w*.55,weight="BOLD"),x,y+.16)
    return VGroup(r,knob,t)
def prize(x,y,car):
    col=S.YELLOW if car else S.GREY
    if car:
        body=RoundedRectangle(width=.62,height=.22,corner_radius=.06,stroke_color=col,fill_color=col,fill_opacity=.5).move_to([x,y-.06,0])
        roof=Polygon([x-.20,y+.05,0],[x-.11,y+.22,0],[x+.12,y+.22,0],[x+.25,y+.05,0],color=col,fill_opacity=.3)
        return VGroup(body,roof,Dot([x-.19,y-.18,0],radius=.065,color=col),Dot([x+.19,y-.18,0],radius=.065,color=col))
    head=Ellipse(width=.32,height=.38,color=col,fill_opacity=.2).move_to([x,y,0])
    return VGroup(head,Line([x-.10,y+.14,0],[x-.22,y+.31,0],color=col),Line([x+.10,y+.14,0],[x+.22,y+.31,0],color=col),Dot([x-.07,y+.04,0],radius=.025,color=col),Dot([x+.07,y+.04,0],radius=.025,color=col))
def rowcase(p,y):
    xs=[-1.35,-.65,.05]
    icons=VGroup(*[prize(x,y,i==p).scale(.77) for i,x in enumerate(xs)])
    frame=RoundedRectangle(width=.61,height=.62,corner_radius=.04,color=S.YELLOW,stroke_width=2).move_to([xs[0],y,0])
    opened=2 if p!=2 else 1
    cross=Cross(icons[opened],stroke_color=S.RED,stroke_width=3)
    result=at(label("STAY" if p==0 else "SWITCH",23,S.GREEN,width=1.04,weight="BOLD"),1.08,y)
    return icons,frame,cross,result

class S1_Question(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Question"];h=title("Would you switch?")
        xs=[-1.21,-.12,.97]
        doors=[door(i+1,x,.85,chosen=i==0) for i,x in enumerate(xs)]
        choice=sub("Your pick: door 1",-.20,S.YELLOW)
        with self.beat(n[0],"One car. Two goats."):
            self.play(FadeIn(h),LaggedStart(*[FadeIn(d,shift=UP*.2) for d in doors],lag_ratio=.2),run_time=1.4)
            self.play(FadeIn(choice),run_time=.6)
        with self.beat(n[1],"The host knows the answer"):
            self.play(doors[2].animate.stretch_to_fit_width(.045).move_to([1.39,.85,0]),run_time=.65)
            self.remove(doors[2])
            goat=prize(xs[2],.85,False)
            self.play(FadeIn(goat),run_time=.5)
            reveal=at(label("GOAT",20,S.GREY,width=.8),xs[2],.16)
            self.play(FadeIn(reveal),run_time=.4)
        with self.beat(n[2],"Stay or switch?"):
            q=card("50 / 50?",-1.02,S.YELLOW,36)
            self.play(FadeIn(q),run_time=.5)
        center=np.array([-.12,-1.97,0])
        track=Circle(radius=.48,color=S.DIM,stroke_width=7).move_to(center)
        def arc(f):return Arc(radius=.48,start_angle=PI/2,angle=-TAU*max(f,.001),arc_center=center,color=S.YELLOW,stroke_width=7)
        ring=arc(1);self.add(track,ring)
        for k in range(5,0,-1):
            t=at(label(str(k),52,S.WHITE,width=.55),-.12,-1.97)
            self.add(t);self.play(Transform(ring,arc((k-1)/5)),run_time=1,rate_func=linear);self.remove(t)

class S2_Cases(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Cases"];h=title("Replay every possibility")
        headers=VGroup(*[at(label(s,20,S.GREY,width=.65),x,2.12) for s,x in zip(["1","2","3"],[-1.35,-.65,.05])])
        rows=[rowcase(i,y) for i,y in enumerate([1.32,.05,-1.22])]
        with self.beat(n[0],"Three equally likely car locations"):
            self.play(FadeIn(h),FadeIn(headers),run_time=.7)
            self.play(LaggedStart(*[FadeIn(r[0]) for r in rows],lag_ratio=.25),run_time=1.3)
            self.play(*[Create(r[1]) for r in rows],run_time=.7)
        with self.beat(n[1],"First guess correct: stay wins"):
            self.play(Create(rows[0][2]),FadeIn(rows[0][3]),run_time=.8)
            self.play(Indicate(rows[0][0][0],color=S.YELLOW),run_time=.6)
        with self.beat(n[2],"First guess wrong: switch wins"):
            for i in [1,2]:
                self.play(Create(rows[i][2]),FadeIn(rows[i][3]),run_time=.7)
                self.play(Indicate(rows[i][0][i],color=S.YELLOW),run_time=.6)
            self.play(FadeIn(sub("Two wins by switching",-2.15,S.GREEN)),run_time=.6)

class S3_Insight(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Insight"];h=title("Switching doubles the odds")
        a=sub("Stay: 33.3%",1.9,S.YELLOW);b=sub("Switch: 66.7%",.8,S.GREEN)
        m1=meter(1/3,1.45,S.YELLOW);m2=meter(2/3,.35,S.GREEN)
        with self.beat(n[0],"The host never reveals the car"):
            self.play(FadeIn(h),FadeIn(a),FadeIn(m1),run_time=.8)
            self.play(FadeIn(b),FadeIn(m2),run_time=.8)
        with self.beat(n[1],"Imagine 100 doors"):
            self.play(*[FadeOut(x) for x in [a,b,m1,m2]],Transform(h,title("Now imagine 100 doors")),run_time=.6)
            cells=VGroup(*[RoundedRectangle(width=.255,height=.255,corner_radius=.025,stroke_width=1.4,stroke_color=S.YELLOW if i==0 else S.BLUE,fill_color=S.DIM,fill_opacity=1).move_to([-.12+(i%10-4.5)*.30,.42+(4.5-i//10)*.30,0]) for i in range(100)])
            self.play(LaggedStart(*[FadeIn(c) for c in cells],lag_ratio=.008),run_time=1.3)
            self.play(*[cells[i].animate.set_opacity(.10) for i in range(1,99)],run_time=1.3)
            self.play(cells[99].animate.set_stroke(S.GREEN,width=3).set_fill(S.GREEN,opacity=.45),run_time=.5)
            result=sub("1% vs 99%",-1.62,S.GREEN)
            self.play(FadeIn(result),run_time=.5)
        with self.beat(n[2],"Switch whenever your first pick is wrong"):
            self.play(FadeOut(cells),FadeOut(result),Transform(h,title("The Monty Hall paradox")),run_time=.6)
            self.play(FadeIn(card("3 doors: 2 in 3",1.35,S.GREEN,34)),run_time=.7)
            self.play(FadeIn(card("100 doors: 99 in 100",.10,S.GREEN,34)),run_time=.7)
            self.play(FadeIn(sub("Did you choose to switch?",-1.35,S.YELLOW)),run_time=.6)
