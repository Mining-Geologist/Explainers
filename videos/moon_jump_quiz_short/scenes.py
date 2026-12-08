from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.moon_jump_quiz_short.narration import NARRATION
from math import sqrt
G_E,G_M=9.80,1.62
H=.5
V=sqrt(2*G_E*H)
HM=V*V/(2*G_M)
assert 3.02<HM<3.03

def astronaut():
    suit="#DCE7F0"
    head=Circle(radius=.15,fill_color=suit,fill_opacity=1,stroke_width=0).move_to([0,.52,0])
    visor=Ellipse(width=.23,height=.15,fill_color="#527F9B",fill_opacity=1,stroke_width=0).move_to([.025,.54,0])
    body=RoundedRectangle(width=.25,height=.32,corner_radius=.06,fill_color=suit,fill_opacity=1,stroke_width=0).move_to([0,.25,0])
    limbs=VGroup(*[Line([x,.12,0],[x,0,0],color=suit,stroke_width=9) for x in (-.07,.07)],Line([-.1,.34,0],[-.19,.18,0],color=suit,stroke_width=7),Line([.1,.34,0],[.19,.18,0],color=suit,stroke_width=7))
    return VGroup(limbs,body,head,visor)

class S1_Jump(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Jump"]
        h=title("Jump onto a lunar roof?")
        s=sub("Same takeoff speed")
        ground=Line([-1.72,-1.5,0],[1.48,-1.5,0],color=S.GREY,stroke_width=3)
        house=VGroup(Rectangle(width=1.0,height=2.7,fill_color="#273747",fill_opacity=1,stroke_color=S.GREY),Rectangle(width=1.12,height=.10,fill_color=S.GREY,fill_opacity=1,stroke_width=0))
        house[0].move_to([.85,-.15,0]);house[1].move_to([.85,1.25,0])
        person=astronaut().move_to([-.95,-1.18,0])
        opts=VGroup(*[card(t,y,S.YELLOW,30) for t,y in zip(["A   1 m","B   3 m","C   10 m"],[1.5,.65,-.2])])
        self.add(h,s,ground,person)
        with self.beat(n[0],"Pick your answer"):
            self.play(FadeIn(opts),run_time=.7)
            self.wait(1.5)
        with self.beat(n[1],"Earth: 9.80 m/s²"):
            self.play(FadeOut(opts),Transform(h,title("First, jump on Earth")),run_time=.5)
            self.play(person.animate.shift(UP*.45),run_time=.55,rate_func=rate_functions.ease_out_quad)
            mark=Line([-.65,-1.05,0],[.35,-1.05,0],color=S.TEAL,stroke_width=3)
            amount=at(label("0.5 m",30,S.TEAL),.75,-.85)
            self.play(Create(mark),FadeIn(amount),run_time=.4)
            self.play(person.animate.shift(DOWN*.45),run_time=.55,rate_func=rate_functions.ease_in_quad)
        with self.beat(n[2],"Moon: 1.62 m/s²"):
            self.play(FadeOut(mark),FadeOut(amount),Transform(h,title("Now jump on the Moon")),FadeIn(house),run_time=.6)
            self.play(person.animate.shift(UP*(HM*.9)),run_time=2.2,rate_func=rate_functions.ease_out_quad)
        with self.beat(n[3],"Same launch speed assumed"):
            result=card("About 3 metres!",-2.05,S.YELLOW,38)
            self.play(FadeIn(result),run_time=.5)
            self.play(Indicate(result,color=S.YELLOW,scale_factor=1.02),run_time=.6)
            self.wait(.4)
