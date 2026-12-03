"""Original illustration of music profiles and cosine similarity."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.audio_twin_short.narration import NARRATION

U=np.array([4.,1.]); V=np.array([8.,2.]); W=np.array([1.,4.])
def cosine(a,b): return float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)))
assert np.isclose(cosine(U,V),1)
assert np.isclose(cosine(U,W),8/17)
# Change comparison profile to [2,5] for the final numerical example.
W=np.array([2.,5.])
assert np.isclose(cosine(U,W),13/np.sqrt(17*29))

def person(x,y,col):
    head=Circle(radius=.11,stroke_width=0,fill_color=col,fill_opacity=1).move_to([x,y+.18,0])
    body=RoundedRectangle(width=.37,height=.29,corner_radius=.08,stroke_width=0,fill_color=col,fill_opacity=.85).move_to([x,y-.04,0])
    return VGroup(head,body)

def profile(vec,y,name,col):
    icon=person(-1.48,y,col)
    nameobj=at(label(name,21,col,width=.65),-1.48,y-.47)
    bars=VGroup()
    for i,(v,c) in enumerate(zip(vec,[S.BLUE,S.YELLOW])):
        x=-.8;yy=y+.16-i*.32
        r=Rectangle(width=float(v)*.225,height=.19,stroke_width=0,fill_color=c,fill_opacity=.85)
        r.move_to([x+r.width/2,yy,0])
        bars.add(r)
        bars.add(at(label(f"{int(v)}",19,c,width=.35),x+r.width+.16,yy))
    return VGroup(icon,nameobj,bars)

class S1_Match(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Match"];h=title("Find your musical twin")
        a=profile(U,1.65,"You",S.BLUE);b=profile(V,.25,"B",S.TEAL);c=profile(W,-1.15,"C",S.YELLOW)
        with self.beat(n[0],"Spotify Wrapped 2026"):
            self.play(FadeIn(h),FadeIn(a),run_time=1.5)
            self.play(LaggedStart(FadeIn(b),FadeIn(c),lag_ratio=.4),run_time=2.2)
        with self.beat(n[1],"Example listening profiles"):
            legend=at(VGroup(label("Electronic",21,S.BLUE),label("Rock",21,S.YELLOW)).arrange(RIGHT,buff=.35),-.12,2.36)
            self.play(FadeIn(legend))
            self.play(Indicate(a[2],color=S.WHITE),run_time=1.4)
        with self.beat(n[2],"Who is the better match?"):
            self.play(Indicate(b[2],color=S.TEAL),Indicate(c[2],color=S.YELLOW),run_time=2)
            self.wait(1.6)

class S2_Direction(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Direction"];h=title("Compare the direction")
        a=axes([0,9,1],[0,6,1],.7,2.5,3.02)
        xlab=at(label("Electronic plays",20,S.BLUE,width=2.6),-.12,-.84)
        ylab=at(label("Rock plays",20,S.YELLOW),-.12,2.26)
        o=a.c2p(0,0)
        # Equal axis units for an honest angle diagram.
        a=Axes(x_range=[0,9,1],y_range=[0,6,1],x_length=3.0,y_length=2.0,tips=False,
               axis_config={"color":S.GREY,"stroke_width":1.4,"include_ticks":False}).move_to([-.12,.85,0])
        o=a.c2p(0,0)
        def arr(v,col):return Arrow(o,a.c2p(*v),buff=0,color=col,stroke_width=5,max_tip_length_to_length_ratio=.18)
        aa=arr(U,S.BLUE);bb=arr(V,S.TEAL);cc=arr(W,S.YELLOW)
        # Draw longer arrow first so shorter collinear arrow stays visible.
        with self.beat(n[0],"Plays become vectors"):
            self.play(FadeIn(h,ylab,xlab),Create(a))
            self.play(GrowArrow(bb),GrowArrow(cc),run_time=2)
            self.play(GrowArrow(aa),run_time=1)
        with self.beat(n[1],"Same direction, different length"):
            ang=np.arccos(cosine(U,W))
            arc=Arc(radius=.55,start_angle=np.arctan2(U[1],U[0]),angle=ang,color=S.YELLOW,stroke_width=3).move_arc_center_to(o)
            self.play(Create(arc),run_time=1.4)
            self.play(FadeIn(card("Angle, not total plays",-1.62,S.TEAL,27)))
        with self.beat(n[2],"Cosine similarity"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not h and m.get_center()[1]>-2.5])
            self.play(FadeIn(card(f"B: {cosine(U,V):.2f}",1.05,S.TEAL,45)))
            self.play(FadeIn(card(f"C: {cosine(U,W):.2f}",-.05,S.YELLOW,45)))
            self.play(FadeIn(sub("1 = identical direction",-1.18,S.GREY)))

class S3_Distinctive(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Distinctive"];h=title("The rare taste matters")
        rng=np.random.default_rng(12)
        coords=[[-1.52+(i%10)*.30,1.80-(i//10)*.28,0] for i in range(80)]
        dots=VGroup(*[Dot(p,radius=.064,color=S.BLUE) for p in coords])
        rare=[7,18,36,57,65]
        popular=sub("Shared popular artist",2.40,S.BLUE)
        with self.beat(n[0],"Common tastes vs. distinctive tastes"):
            self.play(FadeIn(h,popular),LaggedStart(*[FadeIn(d) for d in dots],lag_ratio=.013),run_time=2.5)
            self.play(LaggedStart(*[dots[i].animate.set_color(S.YELLOW).scale(1.45) for i in rare],lag_ratio=.2),run_time=1.9)
        with self.beat(n[1],"Shared unusual favorite"):
            self.play(*[dots[i].animate.set_opacity(.16) for i in range(80) if i not in rare],run_time=1.5)
            self.play(FadeIn(card("A smaller, distinctive group",-1.08,S.YELLOW,26)))
            self.play(FadeIn(sub("Illustration, not Spotify data",-1.84,S.GREY)))
        with self.beat(n[2],"Math makes connections"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Same direction",.95,S.TEAL,33)),FadeIn(card("Shared distinctive taste",-.1,S.YELLOW,27)))
            self.play(FadeIn(sub("Exact matching formula undisclosed",-1.43,S.GREY)))
