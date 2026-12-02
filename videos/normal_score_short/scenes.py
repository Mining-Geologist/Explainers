"""Native 9:16 normal-score explainer. No landscape cropping."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np
from contextlib import contextmanager
from manim import *
from explainer import style as S
from explainer.components import ExplainerScene, text
from videos.normal_score_short.narration import NARRATION
from videos.normal_score_short.model import (
    N,RANK,P,Z,Y,NORMAL,EXAMPLE,MID,RAW_EDGES,NORMAL_EDGES,validate,
)
# Height stays at the standard 8 scene units; width matches native 9:16.
config.frame_height=8
config.frame_width=4.5
validate()
LOW=ManimColor(S.BLUE)
HIGH=ManimColor(S.YELLOW)

def color(i):
    return interpolate_color(LOW,HIGH,float(i/(N-1)))

def label(s,size=27,col=S.WHITE,width=3.58,**kw):
    t=text(s,size,col,**kw)
    if t.width>width: t.scale_to_fit_width(width)
    return t

def at(m,x,y):
    return m.move_to([x,y,0])

def title(s):
    return at(label(s,40,S.WHITE,weight="BOLD"),-.12,3.0)

def small(s,y=2.33,col=S.GREY):
    return at(label(s,24,col),-.12,y)

def equation(s,col=S.WHITE,scale=.9):
    m=MathTex(s,color=col).scale(scale)
    if m.width>3.55:m.scale_to_fit_width(3.55)
    return m

def card(s,y,col=S.YELLOW):
    t=label(s,30,col,width=3.22,weight="BOLD")
    r=RoundedRectangle(width=t.width+.28,height=t.height+.25,
        corner_radius=.1,stroke_color=col,stroke_width=1.6,
        fill_color=S.BG,fill_opacity=.95)
    return at(VGroup(r,t),-.12,y)

class ShortScene(ExplainerScene):
    @contextmanager
    def beat(self,spoken,caption):
        # Short visual captions in the mobile-safe area; full narration is in SRT.
        c=at(label(caption,26,S.WHITE,width=3.28,weight="BOLD"),-.15,-2.82)
        self.add(c)
        with self.narrate(spoken) as tracker:
            yield tracker
        self.remove(c)

def axis(xrange,yrange,y,height=1.65,width=3.1):
    return Axes(x_range=xrange,y_range=yrange,x_length=width,y_length=height,
        tips=False,axis_config={"color":S.GREY,"stroke_width":1.6,
        "include_ticks":False}).move_to([-.18,y,0])

def hist(ax,values,edges):
    count=np.histogram(values,edges)[0]/N
    bars=VGroup()
    for i,v in enumerate(count):
        x0,x1=edges[i:i+2]; x=(x0+x1)/2
        bottom=ax.c2p(x,0)
        h=max(.006,float(np.linalg.norm(ax.c2p(x,v)-bottom)))
        w=float(np.linalg.norm(ax.c2p(x1,0)-ax.c2p(x0,0)))*.94
        # Distribution color follows the rank of observations in each bin.
        idx=np.flatnonzero((values>=x0)&(values<x1))
        col=color(float(idx.mean())) if len(idx) else S.DIM
        r=Rectangle(width=w,height=h,stroke_width=0,fill_color=col,fill_opacity=.9)
        bars.add(r.move_to(bottom,aligned_edge=DOWN))
    return bars

def axis_labels(ax,values,y=0):
    return VGroup(*[label(str(v),16,S.GREY,width=.7).next_to(ax.c2p(v,y),DOWN,buff=.09)
                    for v in values])

def sorted_dots(values,y,width=3.06):
    lo,hi=float(np.min(values)),float(np.max(values))
    return VGroup(*[Dot(np.array([-.18-width/2+width*(v-lo)/(hi-lo),y,0]),
                        color=color(i),radius=.025) for i,v in enumerate(values)])

def rank_line(y):
    return Line([-1.71,y,0],[1.35,y,0],stroke_color=S.DIM,stroke_width=1.8)

class S1_TheProblem(ShortScene):
    def construct(self):
        n=NARRATION["S1_TheProblem"]
        h=title("Turn gold into a bell curve?")
        ax=axis([0,13,1],[0,.5,.1],.98)
        b=hist(ax,Z,RAW_EDGES); ticks=axis_labels(ax,[0,4,8,12])
        raw=small("Original gold grades (g/t)",2.08,S.YELLOW)
        d=sorted_dots(Z,-1.3); line=rank_line(-1.3)
        with self.beat(n[0],"Can we keep the same ranks?"):
            self.play(FadeIn(h),Create(ax),FadeIn(ticks,raw),run_time=1.2)
            self.play(LaggedStart(*[GrowFromEdge(r,DOWN) for r in b],lag_ratio=.07),run_time=2.3)
            self.play(Create(line),FadeIn(d),run_time=1)
        std=(Z-Z.mean())/Z.std()
        se=(RAW_EDGES-Z.mean())/Z.std()
        ax2=axis([float(se[0]),float(se[-1]),1],[0,.5,.1],.98)
        ticks2=axis_labels(ax2,[-1,0,1,2,3])
        with self.beat(n[1],"Z-score ≠ normal score"):
            self.play(Transform(ax,ax2),Transform(b,hist(ax2,std,se)),
                Transform(ticks,ticks2),Transform(raw,small("Standardized: same skew",2.08,S.YELLOW)),run_time=2)
            self.play(FadeIn(at(equation(r"(z-\bar z)/s",S.GREY),-.12,-.45)))
        with self.beat(n[2],"Preserve order. Change spacing."):
            self.play(FadeOut(ax,b,ticks,raw,line,d),*[FadeOut(x) for x in list(self.mobjects)
                if isinstance(x,MathTex)],run_time=.8)
            self.play(FadeIn(card("Normal-score transformation",.65)),run_time=1.2)
            old=sorted_dots(Z,-.45); new=sorted_dots(Y,-.45)
            self.play(FadeIn(old))
            self.play(Transform(old,new),run_time=2.8)

class S2_RankAndProbability(ShortScene):
    def construct(self):
        n=NARRATION["S2_RankAndProbability"]
        h=title("1 · Rank the observations")
        a=axis([0,13,1],[0,1,.2],.65,height=2.45)
        ticks=axis_labels(a,[0,4,8,12])
        dots=VGroup(*[Dot(a.c2p(z,p),radius=.032,color=color(i)) for i,(z,p) in enumerate(zip(Z,P))])
        yl=small("Cumulative probability",2.18)
        path=VMobject(color=S.TEAL,stroke_width=3).set_points_as_corners([a.c2p(z,p) for z,p in zip(Z,P)])
        with self.beat(n[0],"Smallest → largest"):
            self.play(FadeIn(h),Create(a),FadeIn(ticks,yl))
            self.play(LaggedStart(*[FadeIn(d,scale=1.8) for d in dots],lag_ratio=.015),run_time=2.7)
            self.play(Create(path),run_time=1.5)
        f=at(equation(r"p_i=\frac{i-0.5}{N}",S.TEAL,1.15),-.12,-1.53)
        with self.beat(n[1],"Use the rank midpoint"):
            self.play(Write(f),run_time=1.3)
        i=EXAMPLE; q=a.c2p(Z[i],P[i])
        marker=Circle(radius=.09,color=S.YELLOW,stroke_width=3).move_to(q)
        lines=VGroup(DashedLine(a.c2p(Z[i],0),q,color=S.YELLOW),DashedLine(a.c2p(0,P[i]),q,color=S.YELLOW))
        pf=at(equation(r"p=\frac{64.5}{81}\approx0.796",S.YELLOW,.9),-.12,-1.55)
        with self.beat(n[2],"Same percentile: about 80%"):
            self.play(Create(lines),Create(marker),Transform(f,pf),run_time=2.2)
            self.play(Indicate(marker,color=S.YELLOW))

class S3_QuantileMatch(ShortScene):
    def construct(self):
        n=NARRATION["S3_QuantileMatch"]
        h=title("2 · Match the normal quantile")
        a=axis([-3,3,1],[0,1,.2],.8,height=2.5)
        ticks=axis_labels(a,[-3,0,3])
        c=a.plot(lambda v:NORMAL.cdf(float(v)),x_range=[-3,3],color=S.TEAL,stroke_width=4)
        tag=small("Standard normal CDF",2.33,S.TEAL)
        i=EXAMPLE; q=a.c2p(Y[i],P[i])
        marker=Dot(q,radius=.067,color=S.YELLOW)
        horizontal=DashedLine(a.c2p(-3,P[i]),q,color=S.YELLOW,stroke_width=2.5)
        vertical=DashedLine(q,a.c2p(Y[i],0),color=S.YELLOW,stroke_width=2.5)
        ptag=label("0.796",19,S.YELLOW,width=.65).next_to(a.c2p(-3,P[i]),UP,buff=.08)
        val=at(equation(r"y=\Phi^{-1}(p)\approx0.83",S.YELLOW,1),-.12,-1.43)
        with self.beat(n[0],"Keep p. Read the new value."):
            self.play(FadeIn(h,tag),Create(a),FadeIn(ticks),Create(c),run_time=2)
            self.play(Create(horizontal),FadeIn(ptag,marker),run_time=1.4)
            self.play(Create(vertical),Write(val),run_time=1.6)
        med=Dot(a.c2p(0,.5),color=S.WHITE,radius=.065)
        low=Dot(a.c2p(Y[0],P[0]),color=S.BLUE,radius=.065)
        high=Dot(a.c2p(Y[-1],P[-1]),color=S.YELLOW,radius=.065)
        with self.beat(n[1],"Median → 0"):
            self.play(FadeOut(horizontal,vertical,ptag,marker,val),FadeIn(med,low,high))
            self.play(Indicate(med))
        top=sorted_dots(Z,1.25); bottom=sorted_dots(Y,-.75)
        topname=small("Original grades",1.95,S.YELLOW)
        bottomname=small("Normal scores",-.13,S.TEAL)
        topaxis=rank_line(1.25); bottomaxis=rank_line(-.75)
        links=VGroup(*[Line(top[i].get_center(),bottom[i].get_center(),stroke_color=color(i),
                   stroke_width=.6,stroke_opacity=.42) for i in range(0,N,3)])
        with self.beat(n[2],"Every rank gets a new score"):
            self.play(FadeOut(a,c,ticks,tag,med,low,high),FadeIn(topname,bottomname,topaxis,bottomaxis,top))
            self.play(LaggedStart(*[TransformFromCopy(top[i],bottom[i]) for i in range(N)],lag_ratio=.012),run_time=3.1)
            self.play(Create(links),run_time=1.6)

class S4_WhyItMatters(ShortScene):
    def construct(self):
        n=NARRATION["S4_WhyItMatters"]
        h=title("3 · A new distribution")
        a=axis([0,13,1],[0,.5,.1],1.22,height=1.5)
        b=axis([-3,3,1],[0,.5,.1],-.85,height=1.5)
        raw=hist(a,Z,RAW_EDGES); gaussian=hist(b,Y,NORMAL_EDGES)
        al=small("Original grades",2.17,S.YELLOW); bl=small("Normal scores",.17,S.TEAL)
        ta=axis_labels(a,[0,4,8,12]); tb=axis_labels(b,[-3,0,3])
        bell=b.plot(lambda x:NORMAL.pdf(float(x))*.5,x_range=[-3,3],stroke_color=S.WHITE,stroke_width=2)
        with self.beat(n[0],"Same ranks. Nearly Gaussian."):
            self.play(FadeIn(h,al),Create(a),FadeIn(raw,ta))
            self.play(FadeIn(bl),Create(b),FadeIn(tb),TransformFromCopy(raw,gaussian),run_time=2.7)
            self.play(Create(bell),run_time=1.4)
        summary=at(label(f"Mean {Y.mean():.2f}  ·  SD {Y.std():.2f}",24,S.TEAL),-.12,-2.13)
        with self.beat(n[1],"Useful for Gaussian simulation"):
            self.play(FadeIn(summary))
            self.play(Indicate(gaussian,color=S.TEAL,scale_factor=1.02))
        with self.beat(n[2],"Save the back-transform table"):
            self.play(FadeOut(a,b,raw,gaussian,al,bl,ta,tb,bell,summary))
            tbl=VGroup(*[VGroup(label(f"{Z[i]:.2f} g/t",23,S.YELLOW),
                label("↔",23,S.GREY),label(f"{Y[i]:+.2f}",23,S.TEAL)).arrange(RIGHT,buff=.22)
                for i in [0,MID,EXAMPLE,N-1]]).arrange(DOWN,buff=.3).move_to([-.12,.65,0])
            self.play(LaggedStart(*[FadeIn(r,shift=UP*.08) for r in tbl],lag_ratio=.18),run_time=2)
            self.play(FadeIn(small("Ties · weights · tails",-1.45,S.GREY)))
        with self.beat(n[3],"Normal-score transformation"):
            self.play(FadeOut(*[m for m in list(self.mobjects) if m is not h and
                not (isinstance(m,Text) and m.get_center()[1]<-2.5)]),FadeOut(h),run_time=.8)
            self.play(FadeIn(card("Same ranks.",.65,S.YELLOW)),run_time=.6)
            self.play(FadeIn(card("New distribution.",-.25,S.TEAL)),run_time=.7)
