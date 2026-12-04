from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.dijkstra_path_short.narration import NARRATION
import heapq, math

P={k:np.array([x,y,0.]) for k,x,y in [
    ("S",-.12,1.87),("A",-1.10,.85),("B",.86,.85),
    ("C",-1.10,-.48),("D",.86,-.48),("T",-.12,-1.68)]}
E=[("S","A",6),("S","B",2),("A","B",1),("A","C",3),
   ("B","D",7),("C","D",2),("C","T",5),("D","T",1)]
ADJ={k:[] for k in P}
for a,b,w in E:
    assert w>=0
    ADJ[a].append((b,w)); ADJ[b].append((a,w))
def trace():
    dist={k:math.inf for k in P}; dist["S"]=0
    pred={}; done=set(); steps=[]; queue=[(0,"S")]
    while queue:
        d,a=heapq.heappop(queue)
        if a in done: continue
        done.add(a); updates=[]
        if a!="T":
            for b,w in ADJ[a]:
                if b not in done and d+w<dist[b]:
                    old=dist[b]; dist[b]=d+w; pred[b]=a
                    updates.append((b,w,old,d+w))
                    heapq.heappush(queue,(dist[b],b))
        steps.append((a,d,updates))
        if a=="T": break
    path=["T"]
    while path[-1]!="S":path.append(pred[path[-1]])
    return steps,dist,list(reversed(path))
STEPS,DIST,PATH=trace()
assert [s[0] for s in STEPS]==["S","B","A","C","D","T"]
assert DIST["T"]==9 and PATH==["S","B","A","C","D","T"]
assert [u[3] for u in STEPS[1][2]]==[3,9]
R=.205
def edge_key(a,b):return tuple(sorted((a,b)))
def edge(a,b,color=S.DIM,width=3):
    p,q=P[a],P[b];v=(q-p)/np.linalg.norm(q-p)
    return Line(p+R*v,q-R*v,color=color,stroke_width=width)
def weight_tag(a,b,w):
    mid=(P[a]+P[b])/2
    if (a,b) in [("S","A"),("C","T")]:mid+=LEFT*.13
    elif (a,b) in [("S","B"),("D","T")]:mid+=RIGHT*.13
    elif a in ("A","B") and b in ("C","D"):mid+=RIGHT*.17 if a=="A" else LEFT*.17
    else:mid+=UP*.16
    t=label(str(w),22,S.GREY,width=.30).move_to(mid)
    bg=RoundedRectangle(width=.29,height=.29,corner_radius=.07,stroke_width=0,fill_color=S.BG,fill_opacity=1).move_to(mid)
    return VGroup(bg,t)
def dpos(k):
    if k in ("A","C"):return P[k]+LEFT*.52
    if k in ("B","D"):return P[k]+RIGHT*.52
    return P[k]+RIGHT*.57
def dist_label(k,d,col=S.BLUE):
    return label("∞" if math.isinf(d) else str(d),26,col,width=.48,weight="BOLD").move_to(dpos(k))
def node(k):
    c=Circle(radius=R,color=S.BLUE,stroke_width=3,fill_color=S.BG,fill_opacity=1).move_to(P[k])
    t=label(k,22,S.WHITE,width=.30,weight="BOLD").move_to(P[k])
    return c,t

class S1_Path(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Path"];head=title("Which route is fastest?")
        edges={edge_key(a,b):edge(a,b) for a,b,w in E}
        weights=VGroup(*[weight_tag(a,b,w) for a,b,w in E])
        nodes={k:node(k) for k in P}
        ng=VGroup(*[m for k in P for m in nodes[k]])
        # Drawing order: roads under the labels, nodes above.
        for e in edges.values():e.set_z_index(0)
        weights.set_z_index(3); ng.set_z_index(4)
        short_route=[("S","B"),("B","D"),("D","T")]
        fast_edges=[edge_key(a,b) for a,b in zip(PATH,PATH[1:])]
        info=card("2 + 7 + 1 = 10",-2.24,S.YELLOW,29)
        with self.beat(n[0],"Fewer stops ≠ lower cost"):
            self.play(FadeIn(head),LaggedStart(*[Create(e) for e in edges.values()],lag_ratio=.07),run_time=1.5)
            self.play(FadeIn(weights),LaggedStart(*[FadeIn(m,scale=.8) for m in ng],lag_ratio=.045),run_time=1.2)
            self.play(*[edges[edge_key(a,b)].animate.set_stroke(S.ORANGE,width=7) for a,b in short_route],FadeIn(info),run_time=1)
            pulse=Dot(P["S"],radius=.07,color=S.YELLOW).set_z_index(6)
            self.add(pulse)
            self.play(*[],pulse.animate.move_to(P["B"]),run_time=.55,rate_func=linear)
            self.play(pulse.animate.move_to(P["D"]),run_time=.65,rate_func=linear)
            self.play(pulse.animate.move_to(P["T"]),run_time=.55,rate_func=linear)
            self.remove(pulse)
        distances={k:dist_label(k,0 if k=="S" else math.inf).set_z_index(5) for k in P}
        best={}
        self.ring=None
        def message(s,col=S.YELLOW):
            return card(s,-2.24,col,27)
        def update_msg(s,col=S.YELLOW):
            self.play(Transform(info,message(s,col)),run_time=.35)
        def settle(k):
            if self.ring is not None:
                self.play(FadeOut(self.ring),run_time=.18)
            self.ring=Circle(radius=.30,color=S.YELLOW,stroke_width=2).move_to(P[k]).set_z_index(2)
            self.play(Create(self.ring),nodes[k][0].animate.set_fill(S.TEAL,opacity=.32).set_stroke(S.TEAL,4),distances[k].animate.set_color(S.TEAL),run_time=.48)
        def relax(a,update,show=True):
            b,w,old,new=update
            k=edge_key(a,b)
            ray=edge(a,b,S.YELLOW,7).set_z_index(1)
            self.play(Create(ray),run_time=.33)
            if show:
                expression=f"{int(DIST[a])} + {w} = {new}"
                if not math.isinf(old):expression+=f" < {int(old)}"
                update_msg(expression)
            old_link=best.get(b)
            anim=[Transform(distances[b],dist_label(b,new,S.YELLOW).set_z_index(5))]
            if old_link and old_link!=k:anim.append(edges[old_link].animate.set_stroke(S.DIM,width=3))
            anim.append(edges[k].animate.set_stroke(S.BLUE,width=5))
            self.play(*anim,run_time=.50)
            self.play(FadeOut(ray),run_time=.16)
            best[b]=k
        with self.beat(n[1],"Start: S = 0"):
            self.play(Transform(head,title("Start with distances")),
                *[edges[edge_key(a,b)].animate.set_stroke(S.DIM,width=3) for a,b in short_route],
                FadeOut(info),run_time=.65)
            self.play(LaggedStart(*[FadeIn(m) for m in distances.values()],lag_ratio=.07),run_time=.75)
            info=message("Unvisited distances")
            self.play(FadeIn(info),run_time=.35)
            settle("S")
            for u in STEPS[0][2]:relax("S",u)
        with self.beat(n[2],"Always choose the smallest"):
            self.play(Transform(head,title("Pick the smallest distance")),run_time=.55)
            settle("B")
            for u in STEPS[1][2]:relax("B",u)
            self.play(Indicate(distances["A"],color=S.YELLOW,scale_factor=1.16),run_time=.6)
        with self.beat(n[3],"Update only if cheaper"):
            self.play(Transform(head,title("Improve the estimates")),run_time=.4)
            for a,d,updates in STEPS[2:4]:
                settle(a)
                for u in updates:relax(a,u)
        with self.beat(n[4],"Destination is now final"):
            settle("D")
            for u in STEPS[4][2]:relax("D",u)
            settle("T")
            self.play(Transform(head,title("Shortest distance found")),Transform(info,message("Minimum cost = 9",S.TEAL)),run_time=.7)
            self.play(Flash(P["T"],color=S.YELLOW,flash_radius=.35,line_length=.12,num_lines=9),run_time=.7)
        with self.beat(n[5],"Dijkstra: nonnegative weights"):
            self.play(FadeOut(self.ring),*[edges[k].animate.set_stroke(S.DIM,width=3) for k in edges if k not in fast_edges],run_time=.6)
            for k in reversed(fast_edges):
                self.play(edges[k].animate.set_stroke(S.YELLOW,width=7),run_time=.28)
            self.play(Transform(head,title("Dijkstra's algorithm")),Transform(info,message("2 + 1 + 3 + 2 + 1 = 9",S.YELLOW)),run_time=.6)
            dot=Dot(P["S"],color=S.YELLOW,radius=.075).set_z_index(7);self.add(dot)
            for k in PATH[1:]:
                self.play(dot.animate.move_to(P[k]),run_time=.30,rate_func=linear)
            self.remove(dot)
            self.play(Indicate(info,color=S.YELLOW,scale_factor=1.04),run_time=.65)
