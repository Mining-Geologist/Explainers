from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.walking_speed_sunlight_short.narration import NARRATION
D=149597870700
C=299792458
V=1.4
YEAR=31557600
assert 3386<D/V/YEAR<3387 and 499<D/C<500

class S1_Signal(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Signal"]
        h=title("What if sunlight crawled?")
        s=sub("Walking speed: 1.4 m/s")
        sun=Circle(radius=.37,stroke_width=0,fill_color=S.YELLOW,fill_opacity=1).move_to([-1.25,1.25,0])
        earth=Circle(radius=.19,stroke_width=0,fill_color=S.TEAL,fill_opacity=1).move_to([1.12,1.25,0])
        track=Line([-.83,1.25,0],[.89,1.25,0],color=S.GREY,stroke_width=2)
        names=VGroup(at(label("Sun",23,S.YELLOW),-1.25,.68),at(label("Earth",23,S.TEAL),1.12,.68))
        opts=VGroup(*[card(a,y,S.YELLOW,29) for a,y in zip(["A   1 year","B   100 years","C   3,000 years"],[.05,-.7,-1.45])])
        self.add(h,s,sun,earth,track,names)
        with self.beat(n[0],"Make your guess"):
            self.play(LaggedStart(*[FadeIn(x) for x in opts],lag_ratio=.2),run_time=1.1)
            self.wait(1.5)
        with self.beat(n[1],"Actual light travel time"):
            self.play(FadeOut(opts),Transform(s,sub("150 million kilometres")),run_time=.5)
            pulse=Dot(track.get_start(),radius=.075,color=S.YELLOW)
            self.add(pulse)
            self.play(MoveAlongPath(pulse,track),run_time=1.2,rate_func=linear)
            result=card("8 min 19 sec",-1.4,S.YELLOW,36)
            self.play(FadeIn(result),run_time=.5)
        with self.beat(n[2],"Distance divided by speed"):
            self.play(FadeOut(pulse),Transform(h,title("Now at walking speed")),Transform(s,sub("1 year = 44,180 km")),Transform(result,card("150 million / 44,180",-1.4,S.YELLOW,28)),run_time=.7)
            walker=Dot(track.get_start(),radius=.075,color=S.YELLOW)
            self.add(walker)
            self.play(Indicate(walker,color=S.YELLOW,scale_factor=1.4),run_time=.6)
            note=at(label("Too little to see at this scale",22,S.GREY),-.12,-.35)
            self.play(FadeIn(note),run_time=.4)
        with self.beat(n[3],"A hypothetical slow signal"):
            self.play(FadeOut(note),FadeOut(walker),Transform(result,card("About 3,400 years!",-1.4,S.YELLOW,36)),Transform(h,title("The Bronze Age!")),run_time=.7)
            self.play(Indicate(result,color=S.YELLOW,scale_factor=1.02),run_time=.6)
