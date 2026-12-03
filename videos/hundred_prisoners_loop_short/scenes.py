from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.hundred_prisoners_loop_short.narration import NARRATION
from fractions import Fraction
from itertools import permutations

P = 1-sum(Fraction(1,k) for k in range(51,101))
assert abs(float(P)-.3118278206)<1e-10
def mapping(cycles):
    return {x:c[(i+1)%len(c)] for c in cycles for i,x in enumerate(c)}
def success(m,start,budget):
    x=start
    for _ in range(budget):
        x=m[x]
        if x==start:return True
    return False
GOOD=[[1,4,7],[2,5,8],[3,6]]
BAD=[[1,4,7,2,5],[3,6,8]]
assert all(success(mapping(GOOD),i,4) for i in range(1,9))
assert sum(success(mapping(BAD),i,4) for i in range(1,9))==3
assert mapping([[7,42,19]])=={7:42,42:19,19:7}
# Check the exact formula by enumerating a smaller puzzle.
assert sum(all(success(dict(enumerate(p,1)),i,4) for i in range(1,9)) for p in permutations(range(1,9))) == 40320*(1-sum(Fraction(1,k) for k in range(5,9)))

def txt(s,y,col=S.WHITE,size=28):
    return at(label(s,size,col,width=3.4,weight="BOLD"),-.12,y)
def clear(scene,*m):
    scene.play(*[FadeOut(x) for x in m],run_time=.45)

def grid100():
    g=VGroup()
    for i in range(100):
        x=-.12+(i%10-4.5)*.31
        y=.6+(4.5-i//10)*.31
        r=RoundedRectangle(width=.275,height=.275,corner_radius=.025,stroke_color=S.BLUE,
                           stroke_width=1,fill_color=S.BLUE,fill_opacity=.12)
        t=label(str(i+1),12,S.WHITE,width=.22)
        g.add(at(VGroup(r,t),x,y))
    return g

def locker(n,x,y):
    base=RoundedRectangle(width=.90,height=.82,corner_radius=.075,stroke_color=S.BLUE,
                          stroke_width=2,fill_color=S.BG,fill_opacity=1)
    base.move_to([x,y,0])
    door=RoundedRectangle(width=.85,height=.77,corner_radius=.06,stroke_color=S.BLUE,
                          stroke_width=1.6,fill_color=S.DIM,fill_opacity=1).move_to(base)
    handle=Line([x+.27,y+.12,0],[x+.27,y-.12,0],color=S.GREY,stroke_width=3)
    number=at(label(str(n),32,S.WHITE,width=.5,weight="BOLD"),x,y)
    return base,VGroup(door,handle,number)
def slip(n,x,y,col):
    paper=RoundedRectangle(width=.63,height=.55,corner_radius=.045,stroke_color=col,
                           stroke_width=1.8,fill_color=col,fill_opacity=.20).move_to([x,y,0])
    return VGroup(paper,at(label(str(n),35,col,width=.48,weight="BOLD"),x,y))
def loop(nums,cx,cy,r,col):
    pts=[np.array([cx+r*np.sin(TAU*i/len(nums)),cy+r*np.cos(TAU*i/len(nums)),0])
         for i in range(len(nums))]
    nodes=VGroup()
    edges=VGroup()
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)]
        edges.add(Arrow(p,q,buff=.175,stroke_width=2.7,color=col,
                        max_tip_length_to_length_ratio=.25))
        nodes.add(VGroup(Circle(radius=.16,color=col,stroke_width=2,
                                fill_color=S.BG,fill_opacity=1).move_to(p),
                         label(str(nums[i]),18,col,width=.23,weight="BOLD").move_to(p)))
    return edges,nodes

class S1_Rules(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Rules"];h=title("100 prisoners. 100 boxes.")
        g=grid100();limit=card("50 openings each",-1.66,S.YELLOW,32)
        with self.beat(n[0],"Find your own number"):
            self.play(FadeIn(h),LaggedStart(*[FadeIn(row) for row in g],lag_ratio=.013),run_time=2.4)
            self.play(FadeIn(limit),run_time=.7)
        rule=sub("All must succeed",-2.16,S.WHITE)
        with self.beat(n[1],"No communication during the game"):
            self.play(FadeIn(rule),run_time=.7)
            self.play(*[g[i][0].animate.set_fill(S.TEAL,opacity=.42) for i in range(50)],run_time=1.2)
        with self.beat(n[2],"Independent random guesses"):
            self.play(FadeOut(g),FadeOut(limit),FadeOut(rule),run_time=.7)
            eqn=at(eq(r"(1/2)^{100}",S.WHITE,1.25),-.12,1.15)
            tiny=at(eq(r"7.89\times10^{-31}",S.RED,.95),-.12,.14)
            zero=card("Almost zero!",-1.23,S.RED,36)
            self.play(Write(eqn),run_time=1.3)
            self.play(FadeIn(tiny),FadeIn(zero),run_time=.8)
        clear(self,eqn,tiny,zero)
        prompt=sub("Can you beat those odds?",2.27,S.YELLOW)
        center=np.array([-.12,.18,0])
        track=Circle(radius=1.02,stroke_color=S.DIM,stroke_width=10).move_to(center)
        def arc(frac):
            return Arc(radius=1.02,start_angle=PI/2,angle=-TAU*max(frac,.001),
                       arc_center=center,stroke_color=S.YELLOW,stroke_width=10)
        ring=arc(1)
        self.add(prompt,track,ring)
        for k in range(5,0,-1):
            num=at(label(str(k),100,S.WHITE,width=1.2,weight="BOLD"),-.12,.18)
            self.add(num)
            self.play(Transform(ring,arc((k-1)/5)),run_time=1,rate_func=linear)
            self.remove(num)
        self.wait(.15)

class S2_Follow(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Follow"];h=title("Follow the numbers")
        who=card("Prisoner #7",2.22,S.TEAL,29)
        xs=[-1.21,-.12,.97];y=.76
        nums=[7,42,19];contents=[42,19,7]
        boxes=[locker(k,x,y) for k,x in zip(nums,xs)]
        labels=VGroup(*[at(label("BOX "+str(k),19,S.GREY,width=.85),x,1.43)
                        for k,x in zip(nums,xs)])
        for b,d in boxes:self.add(b,d)
        self.add(h,who,labels)
        revealed=[]
        arrows=[]
        def openbox(i,col):
            base,door=boxes[i]
            ticket=slip(contents[i],xs[i],y,col)
            self.play(door.animate.stretch_to_fit_width(.04).move_to(base.get_left()+RIGHT*.025),run_time=.45)
            self.remove(door)
            self.play(FadeIn(ticket,shift=UP*.10),run_time=.4)
            revealed.append(ticket)
        def link(i):
            a=Arrow([xs[i],.22,0],[xs[i+1],.22,0],buff=.10,color=S.TEAL,
                    stroke_width=3,max_tip_length_to_length_ratio=.2)
            arrows.append(a)
            self.play(GrowArrow(a),run_time=.45)
        with self.beat(n[0],"Start at box 7"):
            openbox(0,S.TEAL);link(0);openbox(1,S.TEAL)
        with self.beat(n[1],"Box 19 contains 7!"):
            link(1);openbox(2,S.YELLOW)
            result=card("FOUND IN 3",-1.15,S.YELLOW,36)
            self.play(FadeIn(result),run_time=.6)
        with self.beat(n[2],"The hidden loop closes"):
            back=CurvedArrow([xs[2],-.08,0],[xs[0],-.08,0],angle=-PI/2,
                             color=S.YELLOW,stroke_width=3)
            self.play(Create(back),run_time=1)
            self.play(Indicate(revealed[-1],color=S.YELLOW),run_time=.7)

class S3_Loops(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Loops"];h=title("The hidden loops")
        small=sub("8 boxes • 4 openings allowed",2.35,S.GREY)
        self.add(h,small)
        g1=loop(GOOD[0],-.12,1.05,.60,S.TEAL)
        g2=loop(GOOD[1],-.97,-.43,.57,S.BLUE)
        g3=loop(GOOD[2],.75,-.43,.46,S.PURPLE)
        groups=[g1,g2,g3]
        win=card("3 + 3 + 2 = 8",-1.53,S.TEAL,31)
        yes=sub("All loops fit within 4", -2.13,S.GREEN)
        with self.beat(n[0],"Everyone wins in this shuffle"):
            for e,v in groups:self.play(FadeIn(v),Create(e),run_time=.85)
            self.play(FadeIn(win),FadeIn(yes),run_time=.7)
        with self.beat(n[1],"A single long loop breaks the plan"):
            clear(self,*[x for g in groups for x in g],win,yes)
            e1,v1=loop(BAD[0],-.12,.94,.80,S.RED)
            e2,v2=loop(BAD[1],-.12,-.89,.46,S.TEAL)
            lose=card("5 > 4: team loses",-1.86,S.RED,30)
            self.play(FadeIn(v1),Create(e1),run_time=1.3)
            self.play(FadeIn(v2),Create(e2),FadeIn(lose),run_time=.9)
        with self.beat(n[2],"Longest loop decides the outcome"):
            clear(self,small,e1,v1,e2,v2,lose)
            t=sub("Back to 100 prisoners",2.32,S.GREY)
            chance=txt("50% each",1.38,S.WHITE,48)
            condition=card("Longest loop ≤ 50",.02,S.TEAL,34)
            footer=sub("All succeed together",-1.38,S.GREEN)
            self.play(FadeIn(t),FadeIn(chance),run_time=.65)
            self.play(FadeIn(condition),FadeIn(footer),run_time=.8)

class S4_Odds(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Odds"];h=title("The surprising odds")
        self.add(h)
        with self.beat(n[0],"At most one loop longer than 50"):
            rule=sub("Probability of a loop of length k",2.25,S.GREY)
            f=at(eq(r"1/k",S.YELLOW,1.3),-.12,1.37)
            bad=at(eq(r"P(\mathrm{lose})=\sum_{k=51}^{100}\frac{1}{k}",S.RED,.8),-.12,.25)
            bar=meter(1-float(P),-1.10,S.RED)
            loss=txt("68.82% lose",-1.82,S.RED,32)
            self.play(FadeIn(rule),Write(f),run_time=1)
            self.play(Write(bad),FadeIn(bar),FadeIn(loss),run_time=1.4)
        with self.beat(n[1],"A huge improvement"):
            clear(self,rule,f,bad,bar,loss)
            expr=at(eq(r"1-\sum_{k=51}^{100}\frac{1}{k}",S.WHITE,.9),-.12,1.96)
            big=at(label(f"{float(P)*100:.2f}%",82,S.GREEN,width=3.25,weight="BOLD"),-.12,.70)
            b=meter(float(P),-.20,S.GREEN)
            random=sub("Random guessing: almost 0%",-1.23,S.GREY)
            strategy=sub("Following loops: 31.18%",-1.83,S.GREEN)
            self.play(Write(expr),run_time=1)
            self.play(FadeIn(big,scale=.85),FadeIn(b),run_time=.9)
            self.play(FadeIn(random),FadeIn(strategy),run_time=.6)
        with self.beat(n[2],"Did you figure it out?"):
            clear(self,expr,big,b,random,strategy)
            self.play(FadeIn(txt("Same individual odds",1.38,S.WHITE,35)),
                      FadeIn(card("Shared outcomes",.28,S.TEAL,36)),run_time=.8)
            self.play(FadeIn(card("Comment your guess",-1.25,S.YELLOW,32)),run_time=.7)
