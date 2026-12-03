"""Original generic animation building blocks. Manim CE, no third-party video code."""
from manim import *
from explainer.short_visuals import label, at, S
import numpy as np

def tile_array(rows,cols,step=.22,color=S.BLUE):
    """A regular collection of tiles in row-major order."""
    return VGroup(*[Square(side_length=step*.82,stroke_width=.7,stroke_color=color,
        fill_color=color,fill_opacity=.65).move_to([(c-(cols-1)/2)*step,((rows-1)/2-r)*step,0])
        for r in range(rows) for c in range(cols)])

def bit_blocks(bits,color):
    """One tile per 64 bits; not a complexity or runtime plot."""
    assert bits%64==0
    return VGroup(*[Square(side_length=.23,stroke_width=1,stroke_color=color,
        fill_color=color,fill_opacity=.52).move_to([(i%8-3.5)*.31,(1.5-i//8)*.31,0])
        for i in range(bits//64)])

def chip(color=S.TEAL):
    body=RoundedRectangle(width=.52,height=.42,corner_radius=.05,stroke_color=color,
        stroke_width=1.4,fill_color=S.DIM,fill_opacity=.8)
    core=Square(side_length=.18,color=color,stroke_width=1.4).move_to(body)
    pins=VGroup(*[Line([x,y,0],[x+dx,y+dy,0],color=color,stroke_width=1.2)
        for x,y,dx,dy in [(-.26,-.12,-.07,0),(-.26,0,-.07,0),(-.26,.12,-.07,0),
        (.26,-.12,.07,0),(.26,0,.07,0),(.26,.12,.07,0)]])
    return VGroup(body,core,pins)

def lattice(basis,extent=3,step=.32):
    """Finite illustrative 2D lattice; transform a fixed index set."""
    b=np.asarray(basis,float)
    return VGroup(*[Dot(np.r_[step*(b @ np.array([i,j])),0.],radius=.045,color=S.TEAL)
        for i in range(-extent,extent+1) for j in range(-extent,extent+1)])

def lock_icon(color=S.YELLOW,opened=False):
    body=RoundedRectangle(width=.85,height=.65,corner_radius=.10,stroke_width=2,
        stroke_color=color,fill_color=color,fill_opacity=.19)
    hoop=Arc(radius=.30,start_angle=0,angle=PI,stroke_width=4,color=color).shift(UP*.38)
    if opened: hoop.rotate(-.5,about_point=hoop.get_left()).shift(RIGHT*.15)
    key=VGroup(Dot(radius=.064,color=color),Line(ORIGIN,DOWN*.14,color=color,stroke_width=4))
    return VGroup(hoop,body,key)
