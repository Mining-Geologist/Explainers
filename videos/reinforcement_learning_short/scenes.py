from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.reinforcement_learning_short.narration import NARRATION
from videos.reinforcement_learning_short.model import *

CELL=.74
def pos(s):
    r,c=s
    return np.array([-.12+(c-1.5)*CELL,.55+(1.5-r)*CELL,0.])
def tile(s):
    color=S.GREY if s in WALLS else S.GREEN if s==GOAL else S.RED if s==PIT else S.BLUE if s==START else S.DIM
    fill=color if s in WALLS|{GOAL,PIT} else S.BG
    return RoundedRectangle(width=.68,height=.68,corner_radius=.085,stroke_color=color,stroke_width=2,fill_color=fill,
        fill_opacity=.20 if s in (GOAL,PIT) else .40 if s in WALLS else 1).move_to(pos(s))
def make_board():
    tiles=VGroup(*[tile((r,c)) for r in range(4) for c in range(4)])
    marks=VGroup(label("+10",20,S.GREEN,width=.52,weight="BOLD").move_to(pos(GOAL)),
                 label("−5",20,S.RED,width=.52,weight="BOLD").move_to(pos(PIT)))
    return VGroup(tiles,marks)
def robot(s):
    # A small original geometric robot, no text or external art.
    shell=RoundedRectangle(width=.38,height=.32,corner_radius=.09,stroke_width=2.1,stroke_color=S.BLUE,fill_color=S.BG,fill_opacity=1)
    visor=RoundedRectangle(width=.29,height=.15,corner_radius=.04,stroke_width=0,fill_color=S.BLUE,fill_opacity=.8).shift(UP*.02)
    eyes=VGroup(Dot(LEFT*.065+UP*.02,radius=.024,color=S.BG),Dot(RIGHT*.065+UP*.02,radius=.024,color=S.BG))
    ant=Line(UP*.16,UP*.24,color=S.BLUE,stroke_width=2)
    tip=Dot(UP*.24,radius=.035,color=S.YELLOW)
    return VGroup(shell,visor,eyes,ant,tip).move_to(pos(s)).set_z_index(5)
def path_lines(path,col):
    return VGroup(*[Line(pos(a),pos(b),color=col,stroke_width=7,stroke_opacity=.75).set_z_index(1) for a,b in zip(path,path[1:])])
def setup(scene,heading,subtitle,agent=None):
    h=title(heading);s=sub(subtitle,2.42,S.GREY);board=make_board()
    scene.add(h,s,board)
    if agent is not None:scene.add(agent)
    return h,s,board
def walk(scene,agent,path,col,time=.45):
    trail=path_lines(path,col)
    for j,(a,b) in enumerate(zip(path,path[1:])):
        scene.play(Create(trail[j]),agent.animate.move_to(pos(b)),run_time=time,rate_func=smooth)
    return trail
def policy(q):
    out=VGroup()
    for s,values in q.items():
        a=max(range(4),key=lambda i:values[i]);v=values[a]
        if v<=0:continue
        dr,dc=ACTIONS[a];d=np.array([dc,-dr,0.])
        p=pos(s)
        strength=min(1.,v/10)
        out.add(Arrow(p-d*.16,p+d*.16,buff=0,stroke_width=3.2+strength*2.8,
                      color=interpolate_color(ManimColor(S.BLUE),ManimColor(S.YELLOW),strength),
                      max_tip_length_to_length_ratio=.33).set_z_index(2))
    return out
def batch(ep):
    if ep==0:return card("3 guided attempts",-1.52,S.BLUE,27)
    block=REWARDS[max(0,ep-20):ep]
    wins=sum(r==10 for r in block)
    return card(f"Goals: {wins}/{len(block)} recent runs",-1.52,S.TEAL,27)

class S1_Explore(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Explore"]
        h=title("Can AI learn by itself?");s=sub("A robot. A maze. A reward.",2.42,S.GREY)
        board=make_board();a=robot(START)
        with self.beat(n[0],"No correct answers supplied"):
            self.play(FadeIn(h),FadeIn(s),run_time=.6)
            self.play(LaggedStart(*[FadeIn(x,scale=.8) for x in board[0]],lag_ratio=.06),run_time=1.5)
            self.play(FadeIn(board[1]),GrowFromCenter(a),run_time=.8)
            self.play(Indicate(board[1][0],color=S.GREEN),Indicate(board[1][1],color=S.RED),run_time=1.1)
        with self.beat(n[1],"Action → consequence"):
            t=walk(self,a,DEMO[0][0],S.RED,.65)
            result=card("Reward: −5",-1.72,S.RED,38)
            self.play(FadeIn(result),Flash(pos(PIT),color=S.RED,flash_radius=.30,line_length=.10),run_time=.75)
            self.play(a.animate.set_color(S.RED),run_time=.35)
        with self.beat(n[2],"Learn through interaction"):
            self.play(FadeOut(t),FadeOut(result),FadeOut(a),run_time=.45)
            a=robot(START);self.play(FadeIn(a),run_time=.3)
            t=walk(self,a,DEMO[1][0],S.TEAL,.40)
            result=card("Reward: +10",-1.72,S.GREEN,38)
            self.play(FadeIn(result),Flash(pos(GOAL),color=S.GREEN,flash_radius=.3,line_length=.10),run_time=.8)

class S2_Learn(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Learn"]
        a=robot((1,3));h,s,board=setup(self,"How does it learn?","Q = estimated action value",a)
        active=Square(side_length=.67,color=S.YELLOW,stroke_width=3).move_to(pos((1,3)))
        with self.beat(n[0],"Q values start at zero"):
            self.play(Create(active),run_time=.6)
            # Four separate numeric estimates on the otherwise empty area below the maze.
            center=np.array([-.12,-1.82,0])
            opts=VGroup(*[Arrow(center,center+d*.42,buff=.08,color=S.BLUE,stroke_width=2.5) for d in (UP,DOWN,LEFT,RIGHT)])
            vals=VGroup(*[label("0",21,S.BLUE,width=.3).move_to(center+d*.62) for d in (UP,DOWN,LEFT,RIGHT)])
            self.play(LaggedStart(*[Create(x) for x in opts],lag_ratio=.10),FadeIn(vals),run_time=1.2)
            self.play(Indicate(active,color=S.YELLOW),run_time=.6)
        with self.beat(n[1],"Immediate reward changes Q"):
            self.play(FadeOut(opts),FadeOut(vals),run_time=.4)
            t=walk(self,a,[(1,3),GOAL],S.TEAL,.8)
            result=card("0 + 0.5 × (10 − 0)",-1.50,S.YELLOW,28)
            answer=card("Q = 5",-2.15,S.GREEN,35)
            self.play(FadeIn(result),run_time=.7)
            self.play(FadeIn(answer,scale=.8),run_time=.7)
            self.play(Flash(pos(GOAL),color=S.GREEN,flash_radius=.3,line_length=.1),run_time=.6)
        with self.beat(n[2],"Future value travels backward"):
            self.play(FadeOut(t),FadeOut(a),FadeOut(answer),Transform(active,Square(side_length=.67,color=S.YELLOW,stroke_width=3).move_to(pos((2,3)))),run_time=.5)
            a=robot((2,3));self.play(FadeIn(a),run_time=.4)
            t=walk(self,a,[(2,3),(1,3)],S.YELLOW,.85)
            self.play(Transform(result,card("0 + 0.5 × (0.9 × 5)",-1.50,S.YELLOW,28)),run_time=.7)
            answer=card("Q = 2.25",-2.15,S.TEAL,33)
            self.play(FadeIn(answer,scale=.8),run_time=.65)
            self.play(Indicate(answer,color=S.TEAL,scale_factor=1.05),run_time=.7)

class S3_Train(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Train"]
        h,s,board=setup(self,"Explore or exploit?","Sometimes try something new")
        def meter_pair(ep):
            eps=max(.08,.8*(1-ep/300))
            return VGroup(sub(f"Random actions: {eps*100:.0f}%",-1.32,S.BLUE),meter(eps,-1.70,S.BLUE),
                          sub(f"Best known: {(1-eps)*100:.0f}%",-2.12,S.YELLOW))
        bars=meter_pair(0)
        with self.beat(n[0],"Exploration → exploitation"):
            self.play(FadeIn(bars),run_time=.8)
            for ep in (100,200,300):
                self.play(Transform(bars,meter_pair(ep)),run_time=.9)
        with self.beat(n[1],"A policy emerges from experience"):
            self.play(FadeOut(bars),Transform(h,title("Watch the agent learn")),Transform(s,sub("Training episodes: 0",2.42,S.GREY)),run_time=.6)
            arrows=policy(SNAPSHOTS[0]);score=batch(0)
            self.play(FadeIn(arrows),FadeIn(score),run_time=.6)
            for ep in (5,20,100,300):
                new=policy(SNAPSHOTS[ep])
                self.play(FadeOut(arrows),Transform(s,sub(f"Training episodes: {ep}",2.42,S.GREY)),Transform(score,batch(ep)),run_time=.45)
                arrows=new
                self.play(LaggedStart(*[GrowArrow(x) for x in arrows],lag_ratio=.05),run_time=.85)
            self.play(Indicate(score,color=S.TEAL,scale_factor=1.04),run_time=.55)

class S4_Use(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Use"]
        a=robot(START);h,s,board=setup(self,"Now use what it learned","Greedy policy after training",a)
        arrows=policy(SNAPSHOTS[300]);self.add(arrows)
        with self.beat(n[0],"Six moves to the goal"):
            trail=walk(self,a,FINAL_PATH,S.YELLOW,.55)
            result=card("6 moves • +10 reward",-1.67,S.GREEN,30)
            self.play(FadeIn(result),Flash(pos(GOAL),color=S.GREEN,flash_radius=.30,line_length=.1),run_time=.9)
        with self.beat(n[1],"Learn by acting and adapting"):
            self.play(FadeOut(a),FadeOut(trail),FadeOut(arrows),FadeOut(board),FadeOut(result),FadeOut(s),Transform(h,title("Reinforcement learning")),run_time=.7)
            agent=card("AGENT",1.56,S.BLUE,34)
            env=card("ENVIRONMENT",-.62,S.TEAL,32)
            down=Arrow(np.array([-.86,1.10,0]),np.array([-.86,-.16,0]),buff=0,color=S.BLUE,stroke_width=5)
            up=Arrow(np.array([.62,-.16,0]),np.array([.62,1.10,0]),buff=0,color=S.YELLOW,stroke_width=5)
            actions=label("Action",21,S.BLUE,width=.85).move_to([-1.36,.48,0])
            rewards=label("Reward",21,S.YELLOW,width=.9).move_to([1.16,.48,0])
            self.play(FadeIn(agent),FadeIn(env),run_time=.6)
            self.play(GrowArrow(down),FadeIn(actions),run_time=.6)
            self.play(GrowArrow(up),FadeIn(rewards),run_time=.6)
            takeaway=card("Maximize long-term reward",-1.86,S.YELLOW,28)
            self.play(FadeIn(takeaway),run_time=.6)
