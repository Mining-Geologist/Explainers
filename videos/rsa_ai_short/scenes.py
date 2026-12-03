"""RSA news explainer: native portrait, original visual constructions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.animation_blocks import tile_array, bit_blocks, chip, lattice, lock_icon
from explainer.portrait_quality import CheckedPortraitScene
from videos.rsa_ai_short.narration import NARRATION

assert 7*11==77
assert 896//64==14 and 2048//64==32
assert len(str(2**2047))==617

def heading(s):return title(s)
def line(s,y,col=S.GREY,size=24):return at(label(s,size,col,width=3.35),-.12,y)
def reveal(scene,*mobs):scene.play(LaggedStart(*[FadeIn(m,shift=UP*.07) for m in mobs],lag_ratio=.17),run_time=1.6)

class S1_Rumor(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Rumor"];h=heading("Did AI crack encryption?")
        lock=lock_icon().scale(1.65).move_to([-.12,.65,0])
        halo=Circle(radius=1.13,stroke_width=1.5,color=S.DIM).move_to(lock)
        dots=VGroup(*[Dot(halo.point_from_proportion(k/12),radius=.045,color=S.BLUE) for k in range(12)])
        rumor=card("RSA-2048 cracked?",-1.25,S.RED,31)
        date=line("The viral claim · Nov 2026",-1.95,S.GREY,22)
        with self.beat(n[0],"A rumor is not a proof"):
            self.play(FadeIn(h),Create(halo),FadeIn(lock),run_time=1.6)
            self.play(LaggedStart(*[FadeIn(x,scale=2) for x in dots],lag_ratio=.1),run_time=1.7)
            self.play(FadeIn(rumor,date))
        with self.beat(n[1],"Start with the math"):
            self.play(FadeOut(halo,dots,lock,rumor,date),run_time=.8)
            self.play(FadeIn(card("7 × 11 = ?",.6,S.YELLOW,48)),run_time=1.3)
            self.wait(1.6)

class S2_PrimePuzzle(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_PrimePuzzle"];h=heading("Easy forward. Hard backward.")
        tiles=tile_array(7,11,.255,S.BLUE).move_to([-.12,.55,0])
        rowlab=line("11 columns",1.84,S.YELLOW,24)
        collab=line("7 rows",-1.0,S.TEAL,24)
        f=line("7 × 11 = 77",-1.74,S.WHITE,35)
        with self.beat(n[0],"Multiplication builds the rectangle"):
            self.play(FadeIn(h,rowlab,collab))
            self.play(LaggedStart(*[FadeIn(t,scale=.6) for t in tiles],lag_ratio=.017),run_time=2.8)
            self.play(FadeIn(f))
        scrambled=tiles.copy()
        # A deterministic permutation hides the rectangular grouping without changing tile count.
        rng=np.random.default_rng(17)
        target=[np.array([-.12+(i%9-4)*.25,.7+(3.8-i//9)*.25,0]) for i in rng.permutation(77)]
        for t,p in zip(scrambled,target):t.move_to(p)
        with self.beat(n[1],"Reverse the operation: factor 77"):
            self.play(FadeOut(rowlab,collab,f),Transform(tiles,scrambled),run_time=2.3)
            self.play(FadeIn(card("77 → ? × ?",-1.35,S.YELLOW,38)))
            self.wait(1.2)
            self.play(Transform(tiles,tile_array(7,11,.255,S.TEAL).move_to([-.12,.55,0])),run_time=2.4)
        with self.beat(n[2],"The public product hides its factors"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not h and m.get_center()[1]>-2.5])
            factors=VGroup(card("Secret primes",0,S.TEAL,29),card("Public product",0,S.BLUE,29))
            factors.arrange(DOWN,buff=1.05).move_to([-.12,.55,0])
            arr=Arrow(factors[0].get_bottom(),factors[1].get_top(),buff=.12,color=S.YELLOW)
            self.play(FadeIn(factors[0]),GrowArrow(arr),FadeIn(factors[1]),run_time=2)
            self.play(FadeIn(line("617 digits for RSA-2048",-1.56,S.YELLOW,24)))

class S3_AICompute(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_AICompute"];h=heading("What Claude actually did")
        big=card("RSA-896",1.45,S.YELLOW,48)
        d=line("270-digit public challenge",.56,S.GREY,24)
        date=line("September 19, 2026",-.12,S.BLUE,24)
        with self.beat(n[0],"A real factoring milestone"):
            reveal(self,h,big,d,date)
        with self.beat(n[1],"Split the computation into jobs"):
            self.play(FadeOut(big,d,date))
            hub=chip(S.YELLOW).scale(1.55).move_to([-.12,1.58,0])
            workers=VGroup(*[chip().move_to([-.12+(i%4-1.5)*.80,.44-i//4*.68,0]) for i in range(12)])
            edges=VGroup(*[Line(hub.get_bottom(),w.get_top(),color=S.DIM,stroke_width=1.2) for w in workers])
            workers.set_z_index(2);hub.set_z_index(2)
            self.play(FadeIn(hub),LaggedStart(*[FadeIn(w) for w in workers],lag_ratio=.08),Create(edges),run_time=2.3)
            packets=VGroup(*[Dot(hub.get_bottom(),color=S.YELLOW,radius=.045) for _ in workers])
            self.play(LaggedStart(*[MoveAlongPath(p,e) for p,e in zip(packets,edges)],lag_ratio=.09),run_time=3.1)
            self.remove(*packets)
            self.play(FadeIn(line("Schematic GPU fleet",-1.95,S.GREY,22)))
        with self.beat(n[2],"Engineering, not a new factoring method"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not h and m.get_center()[1]>-2.5])
            metrics=VGroup(card("2,048 GPUs at peak",0,S.YELLOW,30),
                card("10 days elapsed",0,S.BLUE,30),card("~30 GPU-years of work",0,S.TEAL,28)).arrange(DOWN,buff=.34).move_to([-.12,.65,0])
            reveal(self,*metrics)
            self.play(FadeIn(line("Existing number field sieve",-1.65,S.GREY,23)))

class S4_Scale(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Scale"];h=heading("896 bits is not 2,048 bits")
        a=bit_blocks(896,S.TEAL).move_to([-.12,1.2,0]);b=bit_blocks(2048,S.BLUE).move_to([-.12,-.75,0])
        al=line("RSA-896 · factored",2.17,S.TEAL,25)
        bl=line("RSA-2048 · no verified break",.28,S.BLUE,23)
        key=line("1 square = 64 bits",-1.88,S.GREY,23)
        with self.beat(n[0],"Compare the actual key lengths"):
            self.play(FadeIn(h,al,key))
            self.play(LaggedStart(*[FadeIn(t,scale=.7) for t in a],lag_ratio=.07),run_time=1.8)
            self.play(FadeIn(bl),LaggedStart(*[FadeIn(t,scale=.7) for t in b],lag_ratio=.035),run_time=2.3)
        with self.beat(n[1],"Bits are not a runtime scale"):
            self.play(FadeOut(a,b,al,bl,key))
            self.play(FadeIn(card("2.29× as many bits",.85,S.BLUE,30)))
            self.play(FadeIn(card("Not 2.29× the difficulty",-.15,S.YELLOW,29)))
            self.play(FadeIn(line("Factoring grows nonlinearly",-1.36,S.GREY,24)))

class S5_ActualNews(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S5_ActualNews"];h=heading("The November breakthrough")
        a=lattice([[1,0],[0,1]],extent=3,step=.33).move_to([-.12,.75,0])
        b=lattice([[1,.45],[.1,.8]],extent=3,step=.33).move_to(a)
        tag=line("A 2D lattice illustration",-1.13,S.TEAL,24)
        with self.beat(n[0],"A different mathematical problem"):
            self.play(FadeIn(h),LaggedStart(*[FadeIn(d,scale=2) for d in a],lag_ratio=.02),run_time=2)
            self.play(Transform(a,b),FadeIn(tag),run_time=2.6)
            self.play(FadeIn(line("Real problems: many dimensions",-1.82,S.GREY,22)))
        with self.beat(n[1],"Theoretical advance ≠ practical break"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m is not h and m.get_center()[1]>-2.5])
            self.play(FadeIn(card("Faster in a theoretical limit",1.2,S.TEAL,26)),run_time=1.4)
            self.play(FadeIn(card("Not faster at real key sizes",.18,S.YELLOW,27)),run_time=1.4)
            self.play(FadeIn(line("ML-KEM / ML-DSA not broken",-1.25,S.GREY,24)))
        with self.beat(n[2],"AI research is advancing"):
            self.play(*[FadeOut(m) for m in list(self.mobjects) if m.get_center()[1]>-2.5])
            self.play(FadeIn(lock_icon(S.TEAL).scale(1.3).move_to([-.12,1.3,0])),run_time=1.2)
            self.play(FadeIn(card("RSA-2048: no verified break",-.12,S.TEAL,26)))
            self.play(FadeIn(line("As of December 2, 2026",-1.02,S.GREY,23)))
            self.play(FadeIn(line("Evidence matters more than rumors",-1.75,S.YELLOW,24)))
