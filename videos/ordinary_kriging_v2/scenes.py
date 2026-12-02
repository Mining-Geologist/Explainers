"""Visual-first explainer. Orthographic-style 3D projections in Cairo.
All geometry, weights and slice colours derive from the same numerical model.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
from manim import *
from explainer import style as S
from explainer.components import ExplainerScene, text, title_card
from videos.ordinary_kriging_v2.narration import NARRATION
from videos.ordinary_kriging_v2.model import (
    COLLARS, P, Z, TARGET, SCALES, C, W, EST, VAR, IDW, IDW_EST,
    HOLE_W, HOLE_IDW, covariance, predict, validate,
)

validate()
LOW = ManimColor("#245B91")
HIGH = ManimColor("#F7D96F")
VLOW = ManimColor("#251D42")
VHIGH = ManimColor("#D8BAF7")
HOLES = "ABCD"

def label(s, size=29, color=S.WHITE, width=12.7, **kw):
    m = text(s, size, color, **kw)
    if m.width > width:
        m.scale_to_fit_width(width)
    return m

def header(s):
    return label(s, 42, weight="BOLD").to_edge(UP, buff=.38)

def footer(s, color=S.GREY):
    return label(s, 23, color).to_edge(DOWN, buff=.38)

def pos(m, x, y):
    return m.move_to(np.array([x,y,0.]))

def formula(tex, color=S.WHITE, scale=1):
    return MathTex(tex, color=color).scale(scale)

def grade_color(v):
    return interpolate_color(LOW, HIGH, float(np.clip(v/8, 0, 1)))

def variance_color(v):
    return interpolate_color(VLOW, VHIGH, float(np.clip(v, 0, 1)))

def projection(angle=-.65, center=(-1.0,.05), scale=.65, overhead=False):
    """World x east, y north, z elevation. Project in physical units."""
    ca, sa = np.cos(angle), np.sin(angle)
    def p(q):
        x,y,z = np.array(q,dtype=float)-np.array([3.5,3.5,-2.5])
        a,b = ca*x-sa*y, sa*x+ca*y
        return np.array([center[0]+scale*a, center[1]+scale*(b if overhead else .46*b+.86*z),0])
    return p

def line(p,a,b,col=S.GREY,width=1.5,opacity=1.):
    return Line(p(a),p(b),stroke_color=col,stroke_width=width,stroke_opacity=opacity)

def poly(p,coords,col,opacity=.25,stroke=S.DIM):
    return Polygon(*[p(q) for q in coords],stroke_color=stroke,stroke_width=1,
                   fill_color=col,fill_opacity=opacity)

def cube(p,q,color=S.YELLOW,filled=False):
    x,y,z=q; d=.34
    a=[(x+dx*d,y+dy*d,z+dz*d) for dz in [-1,1] for dy in [-1,1] for dx in [-1,1]]
    edges=[(0,1),(0,2),(1,3),(2,3),(4,5),(4,6),(5,7),(6,7),(0,4),(1,5),(2,6),(3,7)]
    g=VGroup()
    if filled:
        for face in [(0,1,5,4),(1,3,7,5),(4,5,7,6)]:
            g.add(poly(p,[a[i] for i in face],color,.72,color))
    for i,j in edges: g.add(line(p,a[i],a[j],color,2.3))
    return g

def world(p, target=True, names=True):
    top=[(-.5,-.5,0),(7.5,-.5,0),(7.5,7.5,0),(-.5,7.5,0)]
    base=VGroup(poly(p,top,S.BLUE,.075))
    for v in np.arange(0,8,1):
        base.add(line(p,(v,-.5,0),(v,7.5,0),S.DIM,1))
        base.add(line(p,(-.5,v,0),(7.5,v,0),S.DIM,1))
    for x,y,z in top:
        base.add(line(p,(x,y,0),(x,y,-5.6),S.DIM,1,.65))
    for i in range(4):
        a,b=top[i],top[(i+1)%4]
        base.add(line(p,(a[0],a[1],-5.6),(b[0],b[1],-5.6),S.DIM,1,.6))
    traces=VGroup()
    dots=VGroup()
    tags=VGroup()
    for i,(x,y) in enumerate(COLLARS):
        traces.add(line(p,(x,y,0),(x,y,-5.5),S.GREY,2.1,.8))
        traces.add(Circle(radius=.075,color=S.WHITE,stroke_width=2).move_to(p((x,y,0))))
        if names:
            tags.add(label(HOLES[i],23,S.WHITE).move_to(p((x,y,0))+UP*(.18 if i!=1 else .4)))
        for j in range(3):
            k=3*i+j
            dots.add(Dot(p(P[k]),radius=.103,color=grade_color(Z[k]),
                         stroke_color=S.WHITE,stroke_width=.6))
    t=cube(p,TARGET) if target else VGroup()
    return VGroup(base,traces,dots,tags,t)

def legend(variance=False):
    cols=VGroup(*[Rectangle(width=.17,height=.19,stroke_width=0,
        fill_color=(variance_color(v) if variance else grade_color(v*8)),fill_opacity=1)
        for v in np.linspace(0,1,24)]).arrange(RIGHT,buff=0)
    l=label("0",18,S.GREY).next_to(cols,LEFT,buff=.13)
    r=label("1+" if variance else "8 g/t",18,S.GREY).next_to(cols,RIGHT,buff=.13)
    return VGroup(cols,l,r)

def connections(p,w,negative=False):
    g=VGroup()
    for q,v in zip(P,w):
        col=(S.RED if v<0 else S.TEAL) if negative else S.ORANGE
        g.add(line(p,q,TARGET,col,1+15*abs(v),.82))
    return g

def bars(values, col, x=4.45, y=.8, scale=3.4):
    g=VGroup()
    for i,v in enumerate(values):
        yy=y-.72*i
        zero=x-.45
        name=pos(label(HOLES[i],23,S.WHITE),x-1.45,yy)
        axis=pos(Line(LEFT*1.1,RIGHT*1.1,color=S.DIM,stroke_width=1),zero+.55,yy)
        b=Rectangle(width=max(abs(v)*scale,.012),height=.21,stroke_width=0,
                    fill_color=(S.RED if v<0 else col),fill_opacity=1)
        b.move_to([zero+np.sign(v)*b.width/2,yy,0])
        num=pos(label(f"{100*v:+.1f}%",23,S.RED if v<0 else col),x+1.65,yy)
        g.add(VGroup(axis,b,name,num))
    return g

def matrix_image(values, width=.27, col=S.PURPLE):
    arr=np.atleast_2d(values)
    g=VGroup()
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            sq=Square(side_length=width,stroke_color=S.BG,stroke_width=.8,
                      fill_color=interpolate_color(ManimColor(S.DIM),ManimColor(col),
                                                   float(np.clip(arr[i,j],0,1))),
                      fill_opacity=1)
            sq.move_to([j*width,-i*width,0])
            g.add(sq)
    return g.center()

# Grid sampled at point centres, not block averages.
XS=np.linspace(-.5,7.5,17)
YS=np.linspace(-.5,7.5,17)
GRID=np.array([[(x+a)/2,(y+b)/2,-3.] for y,b in zip(YS[:-1],YS[1:]) for x,a in zip(XS[:-1],XS[1:])])
_,GRADE_GRID,VAR_GRID=predict(GRID)

def slice_mesh(p,variance=False):
    vals=VAR_GRID if variance else GRADE_GRID
    g=VGroup(); k=0
    for y,b in zip(YS[:-1],YS[1:]):
        for x,a in zip(XS[:-1],XS[1:]):
            color=variance_color(vals[k]) if variance else grade_color(vals[k])
            g.add(Polygon(*[p(q) for q in [(x,y,-3),(a,y,-3),(a,b,-3),(x,b,-3)]],
                          stroke_width=.25,stroke_color=color,fill_color=color,fill_opacity=.9))
            k+=1
    return g

def slice_points(p,variance=False):
    return VGroup(*[Dot(p(P[i]),radius=.08,color=variance_color(0) if variance else grade_color(Z[i]),
        stroke_color=S.WHITE,stroke_width=1.4) for i in [1,4,7,10]])

def slice_frame(p):
    return VGroup(*[line(p,a,b,S.GREY,1.2) for a,b in zip(
        [(-.5,-.5,-3),(7.5,-.5,-3),(7.5,7.5,-3),(-.5,7.5,-3)],
        [(7.5,-.5,-3),(7.5,7.5,-3),(-.5,7.5,-3),(-.5,-.5,-3)])])

class S1_IntoTheGround(ExplainerScene):
    def construct(self):
        n=NARRATION["S1_IntoTheGround"]
        h=header("What lies between our drillholes?")
        p=projection(-.72,center=(0,.0),scale=.73)
        g=world(p,target=False)
        key=legend().to_edge(DOWN,buff=.4)
        with self.narrate(n[0]):
            self.play(FadeIn(h),Create(g[0]),run_time=2)
            self.play(LaggedStart(*[Create(x) for x in g[1]],lag_ratio=.13),run_time=2)
            self.play(FadeIn(g[2]),FadeIn(g[3]),FadeIn(key),run_time=1.5)
            self.add(g)
        p2=projection(.20,center=(0,.0),scale=.73)
        with self.narrate(n[1]):
            self.play(Transform(g,world(p2,target=False)),run_time=4.5)
        target=cube(p2,TARGET)
        q=label("?",40,S.YELLOW).move_to(p2(TARGET)+RIGHT*.58)
        with self.narrate(n[2]):
            self.play(Create(target),FadeIn(q),run_time=1.7)
            self.play(Indicate(target,color=S.YELLOW,scale_factor=1.2))
            self.wait(1.5)

class S2_DistanceAndClustering(ExplainerScene):
    def construct(self):
        n=NARRATION["S2_DistanceAndClustering"]
        h=header("Distance is only half the story")
        p=projection(.2,center=(-2.1,0),scale=.66)
        g=world(p)
        links=connections(p,IDW)
        result=pos(label("3.95 g/t",43,S.ORANGE,weight="BOLD"),4.2,1.75)
        tag=pos(label("Inverse distance²",25,S.ORANGE),4.2,2.5)
        b=bars(HOLE_IDW,S.ORANGE,x=4.0,y=.65)
        with self.narrate(n[0]):
            self.play(FadeIn(h,g))
            self.play(LaggedStart(*[Create(l) for l in links],lag_ratio=.07),run_time=2)
            self.play(FadeIn(tag,result,b),run_time=1.5)
        cluster=VGroup(*[line(p,P[j],P[j+3],S.TEAL,4) for j in range(3)])
        with self.narrate(n[1]):
            self.play(FadeOut(links),Create(cluster),run_time=1.6)
            self.play(Indicate(g[2][0],color=S.TEAL),Indicate(g[2][3],color=S.TEAL))
        q=footer("What if nearby observations share information?",S.YELLOW)
        with self.narrate(n[2]):
            self.play(FadeOut(result,b,tag),FadeIn(q))
            self.play(Indicate(cluster,color=S.YELLOW))
            self.wait(1.8)

class S3_SpatialContinuity(ExplainerScene):
    def construct(self):
        n=NARRATION["S3_SpatialContinuity"]
        h=header("Give the geometry a model")
        left=Dot(LEFT*4+UP*.8,color=S.BLUE,radius=.13)
        right=Dot(LEFT*3+UP*.8,color=S.BLUE,radius=.13)
        link=always_redraw(lambda:Line(left.get_center(),right.get_center(),
            color=S.TEAL,stroke_width=2+6*np.exp(-np.linalg.norm(left.get_center()-right.get_center())/2)))
        ax=Axes(x_range=[0,4,1],y_range=[0,1,.25],x_length=5.0,y_length=2.5,
                tips=False,axis_config={"color":S.GREY,"include_numbers":True,"font_size":18}).move_to(RIGHT*3+DOWN*.35)
        curve=ax.plot(lambda x:np.exp(-x),x_range=[0,4],color=S.PURPLE,stroke_width=4)
        xl=label("Scaled separation",21,S.GREY).next_to(ax,DOWN,buff=.2)
        yl=label("Covariance",21,S.PURPLE).next_to(ax,UP,buff=.2)
        with self.narrate(n[0]):
            self.play(FadeIn(h,left,right),Create(link),Create(ax),FadeIn(xl,yl))
            self.play(right.animate.shift(RIGHT*3),Create(curve),run_time=3.5)
        p=projection(-.68,center=(-2.8,-.1),scale=.76)
        c=np.array([3.5,3.5,-2.5])
        rings=VGroup()
        angles=np.linspace(0,TAU,65)
        for axes in [(0,1),(0,2),(1,2)]:
            points=[]
            for t in angles:
                q=c.copy()
                q[axes[0]]+=SCALES[axes[0]]*np.cos(t)
                q[axes[1]]+=SCALES[axes[1]]*np.sin(t)
                points.append(p(q))
            m=VMobject(color=S.TEAL,stroke_width=2.5).set_points_as_corners(points)
            rings.add(m)
        dirs=VGroup(*[line(p,c,c+np.eye(3)[i]*SCALES[i],S.YELLOW,2.5) for i in range(3)])
        names=VGroup(*[label(s,20,S.YELLOW).move_to(p(c+np.eye(3)[i]*SCALES[i])+offset)
            for i,(s,offset) in enumerate([("E 4 m",RIGHT*.55),("N 3 m",UP*.32),("Z 2 m",UP*.32+LEFT*.25)])])
        with self.narrate(n[1]):
            self.play(FadeOut(left,right,link),Create(rings),Create(dirs),FadeIn(names),run_time=2.5)
        dot=Dot(ax.c2p(1,np.exp(-1)),color=S.YELLOW,radius=.09)
        dash=DashedLine(ax.c2p(1,0),dot.get_center(),color=S.YELLOW)
        fl=footer("Equal modeled correlation  ≠  equal physical distance",S.TEAL)
        with self.narrate(n[2]):
            self.play(Create(dash),FadeIn(dot,fl))
            self.play(Indicate(rings,color=S.YELLOW))
        with self.narrate(n[3]):
            self.play(Transform(fl,footer("Illustrative model: fit and validate directional variograms in practice")))

class S4_Weights(ExplainerScene):
    def construct(self):
        n=NARRATION["S4_Weights"]
        h=header("Account for every spatial relationship")
        p=projection(.20,center=(-2.9,.0),scale=.54)
        g=world(p,names=False)
        network=VGroup()
        for i in range(len(P)):
            for j in range(i):
                if C[i,j]>.30:
                    network.add(line(p,P[i],P[j],S.PURPLE,.5+4*C[i,j],.45))
        with self.narrate(n[0]):
            self.play(FadeIn(h,g),LaggedStart(*[Create(l) for l in network],lag_ratio=.025),run_time=3)
        mat=matrix_image(C).move_to(RIGHT*1.65+DOWN*.1)
        vec=matrix_image(covariance(P,TARGET),col=S.YELLOW).move_to(RIGHT*4.2+DOWN*.1)
        ml=label("Samples × samples",22,S.PURPLE).next_to(mat,UP,buff=.2)
        vl=label("Target",22,S.YELLOW).next_to(vec,UP,buff=.2)
        with self.narrate(n[1]):
            self.play(FadeIn(mat,vec,ml,vl),run_time=2)
            self.play(Indicate(mat,color=S.PURPLE,scale_factor=1.04))
        eq=pos(formula(r"\sum_i w_i=1",S.TEAL,1.1),0,-2.65)
        goal=footer("Minimize model-based prediction error variance")
        with self.narrate(n[2]):
            self.play(Write(eq),FadeIn(goal))
            self.wait(1.6)
        leftbars=bars(HOLE_IDW,S.ORANGE,x=-3.5,y=.65)
        rightbars=bars(HOLE_W,S.TEAL,x=2.9,y=.65)
        a=pos(label("Inverse distance",30,S.ORANGE),-3.3,2.05)
        b=pos(label("Ordinary kriging",30,S.TEAL),3.3,2.05)
        with self.narrate(n[3]):
            self.play(FadeOut(g,network,mat,vec,ml,vl,eq,goal),
                      FadeIn(leftbars,rightbars,a,b),run_time=2)
            self.play(Indicate(rightbars[0],color=S.RED))
            self.play(FadeIn(footer("Negative weights are possible; the total remains 1",S.TEAL)))

class S5_BuildEstimate(ExplainerScene):
    def construct(self):
        n=NARRATION["S5_BuildEstimate"]
        h=header("Let the samples build the estimate")
        p=projection(.2,center=(-2.35,.0),scale=.63)
        g=world(p)
        links=connections(p,W,negative=True)
        with self.narrate(n[0]):
            self.play(FadeIn(h,g))
            self.play(LaggedStart(*[Create(l) for l in links],lag_ratio=.06),run_time=2.7)
        contrib=(W*Z).reshape(4,3).sum(axis=1)
        rows=VGroup(*[VGroup(label("Hole "+HOLES[i],25,S.WHITE),label(f"{v:+.3f}",28,S.RED if v<0 else S.TEAL))
                    .arrange(RIGHT,buff=.55) for i,v in enumerate(contrib)]).arrange(DOWN,buff=.28,aligned_edge=LEFT).move_to(RIGHT*4.0+UP*.4)
        total=pos(label(f"{EST:.2f} g/t",48,S.YELLOW,weight="BOLD"),4,-1.75)
        expr=pos(formula(r"\hat z=\sum_i w_i z_i",S.YELLOW,.94),4,2.3)
        with self.narrate(n[1]):
            self.play(Write(expr),LaggedStart(*[FadeIn(r,shift=RIGHT*.2) for r in rows],lag_ratio=.2),run_time=2)
            self.play(FadeIn(total,scale=.8))
        filled=cube(p,TARGET,grade_color(EST),True)
        with self.narrate(n[2]):
            self.play(FadeOut(links),ReplacementTransform(g[4],filled),run_time=1.5)
            self.play(Indicate(filled,color=S.YELLOW))
            self.play(FadeIn(footer("A prediction at the cube centre, not a block average")))

class S6_RevealTheSlice(ExplainerScene):
    def construct(self):
        n=NARRATION["S6_RevealTheSlice"]
        h=header("One prediction becomes a spatial field")
        p=projection(.2,center=(-.4,.0),scale=.71)
        g=world(p,target=False,names=False)
        frame=slice_frame(p)
        t=ValueTracker(0)
        def moving_target():
            q=TARGET.copy(); q[0]=.5+6*t.get_value()
            _,val,_=predict(q)
            return cube(p,q,grade_color(val[0]),True)
        marker=always_redraw(moving_target)
        with self.narrate(n[0]):
            self.play(FadeIn(h,g),Create(frame),FadeIn(marker))
            self.play(t.animate.set_value(1),run_time=5,rate_func=linear)
        mesh=slice_mesh(p); pts=slice_points(p)
        key=legend().to_edge(DOWN,buff=.35)
        with self.narrate(n[1]):
            self.play(FadeOut(marker,g),run_time=.9)
            self.play(LaggedStart(*[FadeIn(x) for x in mesh],lag_ratio=.007),run_time=4)
            self.play(FadeIn(pts,key))
        p2=projection(0,center=(0,.0),scale=.61,overhead=True)
        with self.narrate(n[2]):
            self.play(Transform(mesh,slice_mesh(p2)),Transform(frame,slice_frame(p2)),
                      Transform(pts,slice_points(p2)),run_time=3.5)
            self.play(FadeIn(Circle(radius=.11,color=S.YELLOW,stroke_width=2.5).move_to(p2(TARGET))))

class S7_Uncertainty(ExplainerScene):
    def construct(self):
        n=NARRATION["S7_Uncertainty"]
        h=header("The map we cannot see: uncertainty")
        p=projection(0,center=(0,.0),scale=.61,overhead=True)
        mesh=slice_mesh(p); frame=slice_frame(p); dots=slice_points(p)
        key=legend().to_edge(DOWN,buff=.35)
        with self.narrate(n[0]):
            self.play(FadeIn(h,mesh,frame,dots,key))
            self.play(Transform(mesh,slice_mesh(p,True)),Transform(dots,slice_points(p,True)),
                      Transform(key,legend(True).to_edge(DOWN,buff=.35)),run_time=3.2)
        ring=Circle(radius=.13,color=S.YELLOW,stroke_width=3).move_to(p(TARGET))
        with self.narrate(n[1]):
            self.play(Create(ring))
            self.play(LaggedStart(*[Indicate(d,color=S.WHITE,scale_factor=2) for d in dots],lag_ratio=.3),run_time=3)
        with self.narrate(n[2]):
            grp=VGroup(mesh,frame,dots,ring)
            self.play(grp.animate.scale(.82).shift(LEFT*2.8),FadeOut(key),run_time=1.7)
            v=pos(formula(r"\sigma_K^2=0.692",S.PURPLE,1.05),3.65,1.0)
            sd=pos(formula(r"\sigma_K=0.832\ \mathrm{g/t}",S.PURPLE,.95),3.65,-.1)
            note=pos(label("Model-based error SD",22,S.GREY),3.65,-.95)
            self.play(Write(v),Write(sd),FadeIn(note))
            self.play(FadeIn(footer("Not a measured error or a complete uncertainty model")))

class S8_Return(ExplainerScene):
    def construct(self):
        n=NARRATION["S8_Return"]
        h=header("From uncertainty to a better question")
        p=projection(.2,center=(-2.3,0),scale=.66)
        g=world(p,target=False)
        t=cube(p,TARGET,grade_color(EST),True)
        a=pos(label(f"{EST:.2f} g/t",48,S.YELLOW,weight="BOLD"),3.9,1.1)
        b=pos(label(f"{np.sqrt(VAR):.2f} g/t",43,S.PURPLE,weight="BOLD"),3.9,-.5)
        at=label("Estimated point grade",23,S.GREY).next_to(a,DOWN,buff=.18)
        bt=label("Model-based error SD",23,S.GREY).next_to(b,DOWN,buff=.18)
        with self.narrate(n[0]):
            self.play(FadeIn(h,g),Create(t),FadeIn(a,b,at,bt),run_time=2)
        notes=VGroup(*[label(s,27,col) for s,col in [
            ("Geological domains",S.BLUE),("Directional variograms",S.TEAL),
            ("Search and block support",S.PURPLE),("Validation",S.GREEN)
        ]]).arrange(DOWN,buff=.33).move_to(RIGHT*3.9)
        with self.narrate(n[1]):
            self.play(FadeOut(a,b,at,bt),LaggedStart(*[FadeIn(x) for x in notes],lag_ratio=.2),run_time=2)
        with self.narrate(n[2]):
            self.play(FadeOut(g,t,notes,h))
            self.play(FadeIn(title_card("Ordinary kriging","Information in the spaces between samples")))
            self.play(FadeIn(footer("Synthetic illustration · see storyboard for assumptions and references")))
