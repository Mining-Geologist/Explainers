from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.europa_gravity_assist_short.narration import NARRATION

assert 10-5==5 and 10+5==15
O=np.array([-.12,.45,0])
def p(x,y):return O+np.array([x,y,0])
def planet():
    c=Circle(radius=.55,fill_color=S.BLUE,fill_opacity=.8,stroke_color=S.TEAL).move_to(O)
    return VGroup(c,Ellipse(width=.65,height=.25,fill_color=S.TEAL,fill_opacity=.8,stroke_width=0).move_to(O+UP*.15),Ellipse(width=.35,height=.2,fill_color=S.TEAL,fill_opacity=.8,stroke_width=0).move_to(O+DOWN*.2))
def ship():
    return VGroup(Rectangle(width=.20,height=.14,fill_color=S.WHITE,fill_opacity=1,stroke_width=0),Rectangle(width=.52,height=.07,fill_color=S.YELLOW,fill_opacity=1,stroke_width=0))
def flypath():
    return VMobject(color=S.YELLOW,stroke_width=3).set_points_smoothly([p(1.45,-1.3),p(.3,-.95),p(-.85,-.5),p(-1.02,.15),p(-.75,.75),p(.3,1.25),p(1.45,1.45)])
def vec(x,y,dx,col):
    return Arrow([x,y,0],[x+dx,y,0],buff=0,color=col,stroke_width=5,max_tip_length_to_length_ratio=.22)
class S1_Flyby(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Flyby"];h=title("Speed without fuel?");e=planet();path=flypath();s=ship().move_to(path.get_start())
        with self.beat(n[0],"Earth flyby • Dec 3, 2026"):
            self.play(FadeIn(h,e,s),Create(path),run_time=2)
            self.play(MoveAlongPath(s,path),run_time=4)
        with self.beat(n[1],"Gravity pulls both ways"):
            self.play(s.animate.move_to(path.get_start()))
            for a in [.2,.5,.8]:
                q=path.point_from_proportion(a)
                self.play(s.animate.move_to(q))
                f=Arrow(q,q+(O-q)*.55,buff=0,color=S.TEAL)
                self.play(GrowArrow(f));self.play(FadeOut(f))
        with self.beat(n[2],"Stationary planet: same far-field speed"):
            self.play(s.animate.move_to(path.get_end()))
            self.play(FadeIn(card("Direction changes",-1.65,S.YELLOW,28)));self.wait(1.5)
class S2_Frame(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Frame"];h=title("Earth is moving");e=planet();path=flypath();s=ship().move_to(path.get_start())
        with self.beat(n[0],"Toy example • not mission speeds"):
            self.play(FadeIn(h,e))
            v=vec(-1.35,1.65,2.45,S.BLUE);t=sub("Planet: 10 km/s right",2.15,S.BLUE)
            self.play(GrowArrow(v),FadeIn(t))
        with self.beat(n[1],"In the planet's reference frame"):
            self.play(FadeOut(v,t),FadeIn(s),Create(path))
            a=card("Incoming: 5 km/s left",-1.65,S.YELLOW,27);self.play(FadeIn(a))
            self.play(MoveAlongPath(s,path),run_time=5)
        with self.beat(n[2],"Same speed, opposite direction"):
            self.play(Transform(a,card("Outgoing: 5 km/s right",-1.65,S.YELLOW,27)));self.wait(1.5)
class S3_Add(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Add"];h=title("Switch to the Sun's frame");self.add(h)
        with self.beat(n[0],"Before the flyby"):
            a=vec(-1.5,1.65,2,S.BLUE);b=vec(.5,.85,-1,S.YELLOW)
            self.play(GrowArrow(a),FadeIn(sub("Planet +10",2.1,S.BLUE)))
            self.play(GrowArrow(b),FadeIn(sub("Relative -5",.35,S.YELLOW)))
            result=vec(-1.5,-.65,1,S.TEAL);c=card("5 km/s",-1.35,S.TEAL,34)
            self.play(GrowArrow(result),FadeIn(c))
        with self.beat(n[1],"After the flyby"):
            # Remove old text before changing direction and result.
            old=[m for m in self.mobjects if m is not h and m is not a and m is not b and m is not result and m is not c and m.get_center()[1]>-2.5]
            self.play(*[FadeOut(m) for m in old])
            self.play(Transform(b,vec(.5,.85,1,S.YELLOW)),FadeIn(sub("Relative +5",.35,S.YELLOW)),FadeIn(sub("Planet +10",2.1,S.BLUE)))
            self.play(Transform(result,vec(-1.5,-.65,3,S.TEAL)),Transform(c,card("15 km/s",-1.35,S.TEAL,34)),run_time=2)
        with self.beat(n[2],"Energy comes from the planet"):
            self.play(FadeIn(sub("Tiny planetary energy loss",-2.05,S.GREY)));self.wait(2)
class S4_Destination(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Destination"];h=title("A boost toward Jupiter");e=planet().scale(.65).move_to([-1.1,-.65,0]);j=Circle(radius=.85,fill_color=S.YELLOW,fill_opacity=.65,stroke_width=0).move_to([.65,1.1,0])
        path=VMobject(color=S.TEAL,stroke_width=3).set_points_smoothly([[-1.5,-1.6,0],[-1.65,-.65,0],[-.9,.05,0],[.1,.25,0],[.65,.25,0]])
        s=ship().move_to(path.get_start())
        with self.beat(n[0],"Schematic • not actual trajectory"):
            self.play(FadeIn(h,e,j,s),Create(path));self.play(MoveAlongPath(s,path),run_time=4)
        with self.beat(n[1],"Jupiter arrival planned for 2030"):
            moon=Circle(radius=.18,fill_color=S.WHITE,fill_opacity=.9,stroke_width=0).move_to([-.65,1.3,0])
            self.play(FadeIn(moon),FadeIn(sub("Europa",1.85,S.WHITE)));self.play(Flash(moon))
        with self.beat(n[2],"Momentum exchange, not free energy"):
            self.play(FadeIn(card("Gravity assist",-1.8,S.TEAL,33)));self.wait(2)
