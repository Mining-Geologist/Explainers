"""Original animated population, chromosome crossover, and seeded evolution."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.genetic_algorithm_short.narration import NARRATION
from videos.genetic_algorithm_short.model import *

DX=.365
DY=.234
def p(step,x):
    return np.array([-.12+(x-4)*DX,-1.32+step*DY,0.])
def course():
    frame=RoundedRectangle(width=3.48,height=3.65,corner_radius=.14,stroke_color=S.DIM,stroke_width=2,fill_color=S.BG,fill_opacity=1).move_to([-.12,.32,0])
    grid=VGroup(*[Line(p(0,x),p(14,x),color=S.DIM,stroke_width=.65,stroke_opacity=.42) for x in range(9)])
    walls=VGroup()
    for step,gaps in GATES.items():
        for x in range(9):
            if x not in gaps:
                base=RoundedRectangle(width=DX+.007,height=.105,corner_radius=.022,stroke_color=S.RED,stroke_width=.6,fill_color=S.RED,fill_opacity=.72).move_to(p(step,x)).set_z_index(3)
                rim=Line(base.get_left()+UP*.025,base.get_right()+UP*.025,color=S.WHITE,stroke_width=.8,stroke_opacity=.55).set_z_index(4)
                walls.add(base,rim)
    launch=Circle(radius=.11,color=S.BLUE,stroke_width=2).move_to(p(0,START)).set_z_index(4)
    goal=VGroup(Circle(radius=.17,color=S.GREEN,stroke_width=2),Circle(radius=.09,color=S.GREEN,stroke_width=2),Dot(radius=.035,color=S.GREEN)).move_to(p(14,GOAL)).set_z_index(4)
    return VGroup(frame,grid,walls,launch,goal)
def rocket():
    hull=Polygon([0,.17,0],[-.09,-.11,0],[0,-.075,0],[.09,-.11,0],color=S.WHITE,stroke_width=1.4,fill_color=S.BLUE,fill_opacity=1)
    core=Dot([0,.02,0],radius=.032,color=S.WHITE)
    flame=Polygon([-.044,-.085,0],[0,-.20,0],[.044,-.085,0],stroke_width=0,fill_color=S.YELLOW,fill_opacity=1)
    return VGroup(flame,hull,core).set_z_index(6)
def trajectory(genes,col=None,heavy=False):
    _,path,success=evaluate(genes)
    coords=[p(*v) for v in path]
    line=VMobject(color=col or (S.GREEN if success else S.BLUE),stroke_width=5 if heavy else 1.45,stroke_opacity=.95 if heavy else .27)
    line.set_points_as_corners(coords)
    return line.set_z_index(2)
def fleet(g):
    return VGroup(*[trajectory(a) for a in HISTORY[g]])
def readout(g):
    return card(f"{wins(g)} / {N} reach target",-1.99,S.GREEN if wins(g) else S.RED,32)
def gene_row(genes,y,colors):
    tiles=VGroup()
    for i,(gene,col) in enumerate(zip(genes,colors)):
        center=np.array([-.12+(i-6.5)*.237,y,0])
        tile=RoundedRectangle(width=.215,height=.35,corner_radius=.035,stroke_color=col,stroke_width=1.1,fill_color=col,fill_opacity=.19).move_to(center)
        direction=np.array([gene*.065,.105,0])
        tail=center-direction*.65
        tip=center+direction*.65
        arr=Arrow(tail,tip,buff=0,color=col,stroke_width=2.1,max_tip_length_to_length_ratio=.48)
        tiles.add(VGroup(tile,arr))
    return tiles
class S1_Challenge(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Challenge"]
        h=title("Can rockets evolve?")
        s=sub("48 rockets • one target",2.42,S.GREY)
        board=course()
        craft=rocket().move_to(p(0,START))
        with self.beat(n[0],"No route supplied"):
            self.play(FadeIn(h),FadeIn(s),FadeIn(board),GrowFromCenter(craft),run_time=.8)
            self.play(Flash(p(14,GOAL),color=S.GREEN,flash_radius=.25,line_length=.12),run_time=.65)
            self.play(Indicate(board[2],color=S.RED,scale_factor=1.015),run_time=.75)
        with self.beat(n[1],"Random instructions"):
            trails=fleet(0)
            self.play(FadeOut(craft),LaggedStart(*[Create(x) for x in trails],lag_ratio=.025),run_time=3.0)
            count=readout(0)
            self.play(FadeIn(count,shift=UP*.12),run_time=.55)
        with self.beat(n[2],"Keep the useful attempts"):
            best=trajectory(HISTORY[0][0],S.YELLOW,True)
            a=rocket().move_to(p(0,START))
            self.play(trails.animate.set_opacity(.16),FadeIn(a),run_time=.45)
            self.play(Create(best),MoveAlongPath(a,best),run_time=1.9,rate_func=linear)
            self.play(Flash(best.get_end(),color=S.RED,flash_radius=.23,line_length=.10),run_time=.55)
            self.play(Transform(s,sub("Generation 0",2.42,S.YELLOW)),run_time=.5)
class S2_Evolution(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Evolution"]
        a,b,cut,raw,child=EXAMPLE
        h=title("Let the best reproduce")
        s=sub("Selection",2.42,S.YELLOW)
        self.add(h,s)
        with self.beat(n[0],"Higher fitness → more chance"):
            samples=[HISTORY[0][i] for i in (0,7,21,40)]
            scores=VGroup()
            for i,g in enumerate(samples):
                y=1.57-i*.76
                score=evaluate(g)[0]
                bg=at(RoundedRectangle(width=2.45,height=.22,corner_radius=.055,stroke_color=S.DIM,fill_color=S.DIM,fill_opacity=.28),-.40,y)
                col=S.YELLOW if i==0 else S.BLUE
                bar=Rectangle(width=max(.02,2.45*max(0,score)/140),height=.19,stroke_width=0,fill_color=col,fill_opacity=.9).align_to(bg,LEFT).match_y(bg)
                val=at(label(str(score),22,col,width=.55),1.27,y)
                scores.add(VGroup(bg,bar,val))
            self.play(LaggedStart(*[FadeIn(x,shift=RIGHT*.12) for x in scores],lag_ratio=.12),run_time=1.4)
            self.play(Indicate(scores[0],color=S.YELLOW,scale_factor=1.03),run_time=.6)
            self.wait(.3)
            self.play(FadeOut(scores),run_time=.4)
        with self.beat(n[1],"Mix two inherited instruction sets"):
            self.play(Transform(s,sub("Crossover",2.42,S.YELLOW)),run_time=.4)
            la=sub("Parent A",1.86,S.BLUE);lb=sub("Parent B",.88,S.YELLOW)
            rowa=gene_row(a,1.45,[S.BLUE]*STEPS);rowb=gene_row(b,.47,[S.YELLOW]*STEPS)
            lc=sub("Offspring",-.45,S.WHITE)
            colors=[S.BLUE]*cut+[S.YELLOW]*(STEPS-cut)
            rowc=gene_row(raw,-.90,colors)
            self.play(FadeIn(la),FadeIn(lb),LaggedStart(*[FadeIn(x) for x in rowa],lag_ratio=.035),LaggedStart(*[FadeIn(x) for x in rowb],lag_ratio=.035),run_time=1.25)
            self.play(FadeIn(lc),run_time=.35)
            self.play(LaggedStart(*[TransformFromCopy(rowa[i] if i<cut else rowb[i],rowc[i]) for i in range(STEPS)],lag_ratio=.055),run_time=1.85)
        with self.beat(n[2],"A few random changes"):
            self.play(Transform(s,sub("Mutation",2.42,S.GREEN)),run_time=.4)
            changed=[i for i in range(STEPS) if child[i]!=raw[i]]
            new=gene_row(child,-.90,[S.GREEN if i in changed else colors[i] for i in range(STEPS)])
            self.play(*[Transform(rowc[i],new[i]) for i in changed],run_time=.65)
            self.play(*[Flash(rowc[i].get_center(),color=S.GREEN,flash_radius=.18,line_length=.08) for i in changed],run_time=.6)
            badge=card("2 elites + 46 offspring",-1.98,S.GREEN,28)
            self.play(FadeIn(badge,shift=UP*.10),run_time=.7)
class S3_Result(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Result"]
        h=title("Watch evolution happen")
        s=sub("Generation 0",2.42,S.YELLOW)
        board=course();trails=fleet(0);count=readout(0)
        self.add(h,s,board,trails,count)
        def generation(g,t=.8):
            nonlocal trails
            new=fleet(g)
            self.play(FadeOut(trails),Transform(s,sub(f"Generation {g}",2.42,S.YELLOW)),Transform(count,readout(g)),run_time=.28)
            trails=new
            self.play(LaggedStart(*[Create(x) for x in trails],lag_ratio=.012),run_time=t)
        with self.beat(n[0],"Selection • crossover • mutation"):
            for g in (1,3,5,7):generation(g,.85)
        with self.beat(n[1],"The first successful route"):
            generation(8,1.15)
            best=trajectory(HISTORY[8][0],S.YELLOW,True)
            a=rocket().move_to(p(0,START))
            self.play(FadeIn(a),run_time=.3)
            self.play(Create(best),MoveAlongPath(a,best),run_time=2.4,rate_func=linear)
            self.play(Flash(p(14,GOAL),color=S.GREEN,flash_radius=.27,line_length=.14),run_time=.55)
            self.play(FadeOut(best),FadeOut(a),run_time=.35)
            generation(10,.85)
            generation(15,.85)
        with self.beat(n[2],"Evolution searches for solutions"):
            generation(20,1.1)
            self.play(Indicate(count,color=S.GREEN,scale_factor=1.035),run_time=.6)
            self.play(Transform(h,title("Genetic algorithms")),run_time=.6)
            best=trajectory(HISTORY[20][0],S.YELLOW,True)
            a=rocket().move_to(p(0,START))
            self.play(FadeIn(a),run_time=.25)
            self.play(Create(best),MoveAlongPath(a,best),run_time=2.35,rate_func=linear)
            self.play(Flash(p(14,GOAL),color=S.GREEN,flash_radius=.27,line_length=.14),run_time=.7)
