from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.eight_balls_two_weighings_short.narration import NARRATION

# Exhaustive decision-tree check, independent of the illustrative animations.
def weigh(left,right,heavy):
    return int(heavy in left)-int(heavy in right)
def solve(heavy):
    a=weigh([1,2,3],[4,5,6],heavy)
    candidates=[1,2,3] if a>0 else [4,5,6] if a<0 else [7,8]
    b=weigh(candidates[:1],candidates[1:2],heavy)
    return candidates[0] if b>0 else candidates[1] if b<0 else candidates[2]
assert all(solve(i)==i for i in range(1,9))

def ball(n,col=S.BLUE,r=.205):
    c=Circle(radius=r,stroke_color=col,stroke_width=2,fill_color=col,fill_opacity=.20)
    dot=Dot(point=LEFT*r*.43+UP*r*.43,radius=.025,color=S.WHITE)
    num=label(str(n),24,col,width=r*1.2,weight="BOLD")
    return VGroup(c,dot,num)

def rowballs(nums,x,y,col=S.BLUE,r=.205,spacing=.11):
    return at(VGroup(*[ball(n,col,r) for n in nums]).arrange(RIGHT,buff=spacing),x,y)

def scale(left=(),right=(),tilt=0,lc=S.BLUE,rc=S.BLUE):
    # Tilt >0 means the left pan is lower; the beam rotates about its fulcrum.
    pivot=np.array([-.12,.34,0])
    a=0.20*tilt
    d=np.array([np.cos(a),np.sin(a),0])
    p=pivot-d*1.02
    q=pivot+d*1.02
    foot=Polygon(pivot,pivot+np.array([-.39,-1.38,0]),pivot+np.array([.39,-1.38,0]),
                 stroke_color=S.GREY,stroke_width=2,fill_color=S.DIM,fill_opacity=.9)
    base=Line(pivot+[-.64,-1.38,0],pivot+[.64,-1.38,0],color=S.GREY,stroke_width=4)
    beam=Line(p,q,stroke_width=5,color=S.YELLOW)
    g=VGroup(foot,base,beam,Dot(pivot,radius=.075,color=S.YELLOW))
    for anchor,nums,col in [(p,left,lc),(q,right,rc)]:
        center=anchor+DOWN*.78
        # Hangers terminate at the edges of a horizontal pan.
        g.add(Line(anchor,center+LEFT*.74,color=S.GREY,stroke_width=1.5),
              Line(anchor,center+RIGHT*.74,color=S.GREY,stroke_width=1.5),
              Line(center+LEFT*.76,center+RIGHT*.76,color=col,stroke_width=4))
        if nums:g.add(rowballs(nums,center[0],center[1]+.22,col,r=.18,spacing=.075))
    return g

def note(s,y=-1.82,col=S.YELLOW):
    return at(label(s,30,col,width=3.25,weight="BOLD"),-.12,y)

class S1_Challenge(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Challenge"]
        h=title("Find the heavier ball")
        a=rowballs([1,2,3,4],-.12,1.82,r=.27,spacing=.20)
        b=rowballs([5,6,7,8],-.12,1.03,r=.27,spacing=.20)
        sc=scale()
        sc.scale(.81).move_to([-.12,-.40,0])
        challenge=card("ONLY 2 WEIGHINGS",-1.91,S.YELLOW,32)
        with self.beat(n[0],"One ball is heavier"):
            self.play(FadeIn(h),FadeIn(a),FadeIn(b),run_time=1.0)
            self.play(FadeIn(sc),FadeIn(challenge),run_time=1)
        with self.beat(n[1],"Can you solve it?"):
            self.play(FadeOut(sc),FadeOut(challenge),FadeOut(a),FadeOut(b),run_time=.5)
            question=sub("Your five seconds start now",2.15,S.GREY)
            self.play(FadeIn(question),run_time=.4)
        center=np.array([-.12,.25,0])
        track=Circle(radius=1.03,stroke_color=S.DIM,stroke_width=9).move_to(center)
        def arc(rem):
            return Arc(radius=1.03,start_angle=PI/2,angle=-TAU*max(rem,.001),
                       arc_center=center,stroke_color=S.YELLOW,stroke_width=9)
        progress=arc(1)
        timerlabel=sub("Think before the reveal",-1.40,S.WHITE)
        self.add(track,progress,timerlabel)
        # One exact one-second animation per digit. No narration or cuts.
        for k in range(5,0,-1):
            num=at(label(str(k),100,S.WHITE,width=1.25,weight="BOLD"),-.12,.25)
            self.add(num)
            self.play(Transform(progress,arc((k-1)/5)),run_time=1,rate_func=linear)
            self.remove(num)
        self.remove(track,progress,timerlabel,question)
        self.add(note("Time's up!",.25,S.YELLOW))
        self.wait(.25)

class S2_First(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_First"]
        h=title("Weighing 1 of 2")
        reserve=sub("Leave two out",2.33,S.GREY)
        aside=rowballs([7,8],-.12,1.65,S.BLUE,r=.23)
        sc=scale([1,2,3],[4,5,6])
        status=note("3 against 3")
        with self.beat(n[0],"Three vs three"):
            self.play(FadeIn(h),FadeIn(sc),FadeIn(reserve),FadeIn(aside),FadeIn(status),run_time=1.4)
        with self.beat(n[1],"Balanced? Check 7 and 8"):
            self.play(Transform(aside,rowballs([7,8],-.12,1.65,S.YELLOW,r=.23)),
                      Transform(sc,scale([1,2,3],[4,5,6],lc=S.GREY,rc=S.GREY)),
                      Transform(status,note("2 candidates")),run_time=1.5)
        with self.beat(n[2],"Tilted? Check the lower side"):
            self.play(Transform(aside,rowballs([7,8],-.12,1.65,S.GREY,r=.23)),
                      Transform(sc,scale([1,2,3],[4,5,6],1,lc=S.YELLOW,rc=S.GREY)),
                      Transform(status,note("3 candidates")),run_time=1.3)
            self.wait(.8)
            self.play(Transform(sc,scale([1,2,3],[4,5,6],-1,lc=S.GREY,rc=S.YELLOW)),run_time=1.3)
            self.wait(.8)

class S3_Second(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Second"]
        h=title("Weighing 2 of 2")
        case=sub("Case A: two candidates",2.35,S.GREY)
        sc=scale([7],[8])
        status=note("Compare one against one")
        with self.beat(n[0],"Lower side = heavier"):
            self.play(FadeIn(h),FadeIn(case),FadeIn(sc),FadeIn(status),run_time=1)
            self.play(Transform(sc,scale([7],[8],-1,lc=S.GREY,rc=S.YELLOW)),
                      Transform(status,note("Example: ball 8")),run_time=1.1)
        thirdlabel=sub("Set one aside",1.94,S.GREY)
        third=rowballs([3],-.12,1.40,S.BLUE,r=.23)
        with self.beat(n[1],"Three candidates? Compare two"):
            self.play(Transform(case,sub("Case B: three candidates",2.35,S.GREY)),
                      Transform(sc,scale([1],[2])),FadeIn(thirdlabel),FadeIn(third),
                      Transform(status,note("Compare 1 and 2")),run_time=1.1)
            self.play(Transform(sc,scale([1],[2],1,lc=S.YELLOW,rc=S.GREY)),
                      Transform(status,note("Example: ball 1")),run_time=1)
        with self.beat(n[2],"Balanced? It's the third ball"):
            self.play(Transform(sc,scale([1],[2],lc=S.GREY,rc=S.GREY)),
                      Transform(third,rowballs([3],-.12,1.40,S.YELLOW,r=.23)),
                      Transform(status,note("Ball 3 is heavier")),run_time=1.3)
            self.play(Indicate(third,color=S.YELLOW),run_time=.7)
        # Clear the diagram before the final challenge; no overlapping captions.
        self.play(*[FadeOut(m) for m in (h,case,sc,status,third,thirdlabel)],run_time=.45)
        with self.beat(n[3],"Did you get it?"):
            self.play(FadeIn(title("Two weighings. Guaranteed.")),
                      FadeIn(rowballs([1,2,3,4],-.12,1.65,S.BLUE,r=.26,spacing=.19)),
                      FadeIn(rowballs([5,6,7,8],-.12,.83,S.BLUE,r=.26,spacing=.19)),run_time=.8)
            self.play(FadeIn(card("Comment YES or NO",-.55,S.YELLOW,35)),run_time=.65)
