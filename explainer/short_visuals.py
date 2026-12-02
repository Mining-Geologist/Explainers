"""Shared mobile-safe layout for original portrait explainers."""
from contextlib import contextmanager
import numpy as np
from manim import *
from explainer import style as S
from explainer.components import ExplainerScene, text

config.frame_height=8
config.frame_width=4.5

def label(s,size=28,col=S.WHITE,width=3.50,**kw):
    t=text(str(s),size,col,**kw)
    if t.width>width:t.scale_to_fit_width(width)
    return t

def at(m,x=0,y=0):
    return m.move_to([x,y,0])

def title(s):
    return at(label(s,39,S.WHITE,weight="BOLD"),-.12,3.02)

def sub(s,y=2.42,col=S.GREY):
    return at(label(s,24,col),-.12,y)

def eq(s,col=S.WHITE,scale=.85):
    t=MathTex(s,color=col).scale(scale)
    if t.width>3.5:t.scale_to_fit_width(3.5)
    return t

def card(s,y,col=S.YELLOW,size=36):
    t=label(s,size,col,width=3.18,weight="BOLD")
    r=RoundedRectangle(width=t.width+.28,height=t.height+.25,corner_radius=.1,
        stroke_color=col,stroke_width=1.5,fill_color=S.BG,fill_opacity=.97)
    return at(VGroup(r,t),-.12,y)

def axes(xr,yr,y=.5,h=2.5,w=3.12):
    return Axes(x_range=xr,y_range=yr,x_length=w,y_length=h,tips=False,
        axis_config={"color":S.GREY,"stroke_width":1.6,"include_ticks":False}).move_to([-.12,y,0])

def ticks(ax,vals,y=0):
    return VGroup(*[label(f"{v:g}",17,S.GREY,width=.62).next_to(ax.c2p(v,y),DOWN,buff=.08) for v in vals])

def yticks(ax,vals,x=0):
    return VGroup(*[label(f"{v:g}",16,S.GREY,width=.55).next_to(ax.c2p(x,v),LEFT,buff=.08) for v in vals])

def lineplot(ax,xs,ys,col=S.TEAL,width=3):
    return VMobject(color=col,stroke_width=width).set_points_as_corners([ax.c2p(x,y) for x,y in zip(xs,ys)])

def meter(value,y=.1,col=S.TEAL):
    base=at(RoundedRectangle(width=3.15,height=.28,corner_radius=.08,stroke_color=S.DIM,
        fill_color=S.DIM,fill_opacity=.4,stroke_width=1),-.12,y)
    fill=Rectangle(width=max(.005,3.15*value),height=.24,stroke_width=0,
        fill_color=col,fill_opacity=.95).align_to(base,LEFT).match_y(base)
    return VGroup(base,fill)

class PortraitScene(ExplainerScene):
    @contextmanager
    def beat(self,spoken,caption):
        t=at(label(caption,27,S.WHITE,width=3.25,weight="BOLD"),-.12,-2.82)
        self.add(t)
        with self.narrate(spoken) as tracker:yield tracker
        self.remove(t)
