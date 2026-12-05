from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.chessboard_domino_puzzle_short.narration import NARRATION

CELLS={(r,c) for r in range(8) for c in range(8)}
CUT={(0,0),(7,7)}
ALT={(0,0),(0,7)}
def counts(cells):
    return tuple(sum((r+c)%2==k for r,c in cells) for k in (0,1))
def horizontal(r,c): return ((r,c),(r,c+1))
ATTEMPT=[horizontal(r,c) for r in range(8) for c in (range(1,7,2) if r==0 else range(0,6,2) if r==7 else range(0,8,2))]
FIX=[horizontal(r,c) for r in range(8) for c in (range(1,7,2) if r==0 else range(0,8,2))]
def verify(pairs,allowed):
    used=[p for pair in pairs for p in pair]
    assert len(used)==len(set(used)) and set(used)<=allowed
    assert all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in pairs)
    return allowed-set(used)
assert counts(CELLS)==(32,32) and counts(CELLS-CUT)==(30,32)
assert len(ATTEMPT)==30 and counts(verify(ATTEMPT,CELLS-CUT))==(0,2)
assert counts(CELLS-ALT)==(31,31) and not verify(FIX,CELLS-ALT)
assert all((r+c)%2!=(a+b)%2 for r,c in CELLS for a,b in CELLS if abs(r-a)+abs(c-b)==1)

STEP=.39
def point(p):
    r,c=p
    return np.array([-.12+(c-3.5)*STEP,.40+(3.5-r)*STEP,0])
def board(cut=()):
    return {p:Square(side_length=STEP-.014,stroke_width=0,fill_color=S.BLUE if sum(p)%2==0 else S.WHITE,fill_opacity=.87).move_to(point(p)) for p in sorted(CELLS-set(cut))}
def tile(pair):
    a,b=pair
    w=STEP*(1+abs(a[1]-b[1]))-.035
    h=STEP*(1+abs(a[0]-b[0]))-.035
    return RoundedRectangle(width=w,height=h,corner_radius=.045,stroke_color=S.YELLOW,stroke_width=2.5,fill_color=S.YELLOW,fill_opacity=.24).move_to((point(a)+point(b))/2)
def tiles(pairs): return VGroup(*[tile(p) for p in pairs])
def note(s,y=-1.72,col=S.YELLOW):return at(label(s,32,col,width=3.35,weight="BOLD"),-.12,y)
def wipe(scene,*objs):scene.play(*[FadeOut(o) for o in objs],run_time=.5)

class S1_Challenge(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Challenge"];h=title("Can you tile this board?")
        cells=board();g=VGroup(*cells.values())
        full=tiles([horizontal(r,c) for r in range(8) for c in range(0,8,2)])
        with self.beat(n[0],"Each domino covers two neighbors"):
            self.play(FadeIn(h),FadeIn(g),run_time=.9)
            self.play(LaggedStart(*[FadeIn(t) for t in full],lag_ratio=.035),run_time=1.8)
        with self.beat(n[1],"Can 31 dominoes cover it?"):
            self.play(FadeOut(full),run_time=.45)
            self.play(*[FadeOut(cells[p],shift=(UP if p==(0,0) else DOWN)*.35) for p in sorted(CUT)],run_time=.7)
            # Explicitly remove the cut squares from the parent group.
            for p in CUT:g.remove(cells[p])
            a=note("62 squares = 31 dominoes")
            self.play(FadeIn(a),run_time=.65)
        self.play(FadeOut(a),run_time=.35)
        for k in range(5,0,-1):
            t=note(str(k),-1.85,S.YELLOW)
            self.add(t);self.wait(1);self.remove(t)

class S2_Attempt(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Attempt"];h=title("Try the obvious approach")
        g=VGroup(*board(CUT).values());ts=tiles(ATTEMPT)
        self.add(h,g)
        with self.beat(n[0],"Two squares remain"):
            self.play(LaggedStart(*[FadeIn(t,shift=UP*.08) for t in ts],lag_ratio=.055),run_time=3)
            holes=VGroup(*[Square(side_length=STEP-.02,color=S.RED,stroke_width=4).move_to(point(p)) for p in sorted(verify(ATTEMPT,CELLS-CUT))])
            self.play(Create(holes),run_time=.65)
            fail=note("30 placed. 2 uncovered.",-1.72,S.RED)
            self.play(FadeIn(fail),run_time=.5)
        with self.beat(n[1],"One blue + one white, always"):
            wipe(self,ts,holes,fail)
            self.play(Transform(h,title("Look at the colors")),run_time=.5)
            t=tile(horizontal(3,2))
            self.play(Create(t),run_time=.55)
            self.play(Transform(t,tile(horizontal(3,3))),run_time=.7)
            self.play(Transform(t,tile(((3,3),(4,3)))),run_time=.7)
            self.play(FadeIn(note("1 blue + 1 white")),run_time=.6)

class S3_Proof(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Proof"];h=title("Count the colors")
        cells=board();g=VGroup(*cells.values());self.add(h,g)
        blue=at(label("32 blue",28,S.BLUE,width=1.45,weight="BOLD"),-.92,-1.57)
        white=at(label("32 white",28,S.WHITE,width=1.45,weight="BOLD"),.75,-1.57)
        with self.beat(n[0],"Both removed corners are blue"):
            self.play(FadeIn(blue),FadeIn(white),run_time=.7)
            self.play(*[FadeOut(cells[p],shift=UP*.2) for p in sorted(CUT)],run_time=.7)
            for p in CUT:g.remove(cells[p])
            self.play(Transform(blue,at(label("30 blue",28,S.BLUE,width=1.45,weight="BOLD"),-.92,-1.57)),run_time=.6)
        with self.beat(n[1],"Every domino removes one of each"):
            for j in range(0,30,5):
                ps=ATTEMPT[j:j+5]
                group=VGroup(*[cells[p] for pair in ps for p in pair])
                self.play(*[FadeOut(cells[p]) for pair in ps for p in pair],
                          Transform(blue,at(label(f"{25-j} blue",28,S.BLUE,width=1.45,weight="BOLD"),-.92,-1.57)),
                          Transform(white,at(label(f"{27-j} white",28,S.WHITE,width=1.45,weight="BOLD"),.75,-1.57)),run_time=.6)
                for m in group:g.remove(m)
            self.play(FadeIn(note("No blue squares left",-2.10,S.RED)),run_time=.5)
        with self.beat(n[2],"Impossible, in every arrangement"):
            self.play(Transform(h,title("The hidden imbalance")),run_time=.6)
            self.play(Indicate(white,color=S.YELLOW),run_time=.7)

class S4_Twist(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Twist"];h=title("Change the missing corners")
        g=VGroup(*board(ALT).values());ts=tiles(FIX)
        with self.beat(n[0],"31 blue + 31 white"):
            self.play(FadeIn(h),FadeIn(g),run_time=.9)
            self.play(LaggedStart(*[FadeIn(t,shift=UP*.06) for t in ts],lag_ratio=.045),run_time=2.6)
            win=note("31 dominoes fit!",-1.70,S.GREEN)
            self.play(FadeIn(win),run_time=.6)
        with self.beat(n[1],"Find what never changes"):
            wipe(self,g,ts,win)
            self.play(Transform(h,title("The power of invariants")),run_time=.6)
            self.play(FadeIn(card("Color balance",.75,S.TEAL,36)),run_time=.7)
            self.play(FadeIn(note("Did you spot the trick?",-.65)),run_time=.7)
