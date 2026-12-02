"""Visual-first cell declustering, all statistics driven by model.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np
from manim import *
from explainer import style as S
from explainer.components import ExplainerScene, text, title_card
from videos.cell_declustering.narration import NARRATION
from videos.cell_declustering.model import (
    P,Z,N,CLUSTER,RAW,SIZE,BINS,SIZES,W,W0,MEANS,RAW_MEAN,MEAN,
    RAW_HIST,WEIGHT_HIST,P3,W3,KEYS3,INV3,COUNTS3,single,offsets,ensemble,weights,validate,
)
validate()
LOW=ManimColor("#245B91")
HIGH=ManimColor(S.YELLOW)
WEIGHT=S.TEAL

def lab(s,size=28,col=S.WHITE,width=12.7,**kw):
    m=text(s,size,col,**kw)
    if m.width>width: m.scale_to_fit_width(width)
    return m

def head(s):
    return lab(s,42,weight="BOLD").to_edge(UP,buff=.4)

def foot(s,col=S.GREY):
    return lab(s,23,col).to_edge(DOWN,buff=.35)

def at(m,x,y):
    return m.move_to([x,y,0])

def eq(s,col=S.WHITE,scale=1):
    return MathTex(s,color=col).scale(scale)

def badge(s,col=S.YELLOW,size=31):
    t=lab(s,size,col,width=11.8)
    b=RoundedRectangle(width=t.width+.5,height=t.height+.33,corner_radius=.12,
        stroke_color=col,stroke_width=1.7,fill_color=S.BG,fill_opacity=.96)
    return VGroup(b,t)

def projection(cx=-3.35,cy=-.15,scale=.42):
    def p(q):
        x,y=q[:2]
        return np.array([cx+(x-6)*scale,cy+(y-6)*scale,0.])
    return p

def grade(v):
    return interpolate_color(LOW,HIGH,float(np.clip(v/8.5,0,1)))

def board(p):
    corners=[(0,0),(12,0),(12,12),(0,12)]
    bg=Polygon(*[p(q) for q in corners],stroke_color=S.GREY,stroke_width=1.5,
        fill_color=S.DIM,fill_opacity=.12)
    tick=VGroup()
    for k in [0,3,6,9,12]:
        tick.add(lab(str(k),15,S.GREY).next_to(p((k,0)),DOWN,buff=.12))
        if k not in [0,12]:
            tick.add(lab(str(k),15,S.GREY).next_to(p((0,k)),LEFT,buff=.12))
    return VGroup(bg,tick)

def dots(p):
    return VGroup(*[Dot(p(q),radius=.066,color=grade(v),
        stroke_color=S.WHITE,stroke_width=.4) for q,v in zip(P,Z)])

def halos(p,w):
    # Circle area, not radius, is proportional to normalized weight.
    return VGroup(*[Circle(radius=.95*np.sqrt(v),stroke_color=WEIGHT,stroke_width=2.0,
        fill_color=WEIGHT,fill_opacity=.09).move_to(p(q)) for q,v in zip(P,w)])

def grid(p,size,origin=(0,0),fill=True):
    _,keys,_,_=single(P,size,origin)
    ox,oy=origin
    occ={tuple(k) for k in keys}
    ix=range(int(np.floor(-ox/size)),int(np.ceil((12-ox)/size)))
    iy=range(int(np.floor(-oy/size)),int(np.ceil((12-oy)/size)))
    g=VGroup()
    # At the very fine limit, draw light grid lines rather than thousands of squares.
    if size<.75:
        for i in ix:
            x=ox+i*size
            if 0<x<12: g.add(Line(p((x,0)),p((x,12)),stroke_color=S.DIM,stroke_width=.55))
        for j in iy:
            y=oy+j*size
            if 0<y<12: g.add(Line(p((0,y)),p((12,y)),stroke_color=S.DIM,stroke_width=.55))
        return g
    for i in ix:
        for j in iy:
            a,b=max(0,ox+i*size),min(12,ox+(i+1)*size)
            c,d=max(0,oy+j*size),min(12,oy+(j+1)*size)
            if b-a<1e-6 or d-c<1e-6: continue
            active=(i,j) in occ and fill
            g.add(Polygon(*[p(q) for q in [(a,c),(b,c),(b,d),(a,d)]],
                stroke_color=WEIGHT if active else S.DIM,stroke_width=1.2,
                fill_color=WEIGHT,fill_opacity=.105 if active else 0))
    return g

def legend(p):
    g=VGroup(*[Rectangle(width=.14,height=.17,stroke_width=0,fill_color=grade(v),fill_opacity=1)
              for v in np.linspace(0,8.5,20)]).arrange(RIGHT,buff=0)
    return VGroup(g,lab("0",17,S.GREY).next_to(g,LEFT,buff=.12),
        lab("8.5 g/t",17,S.GREY).next_to(g,RIGHT,buff=.12))

def ring_cluster(p):
    return Polygon(*[p(q) for q in [(1.75,6.75),(4.45,6.75),(4.45,9.25),(1.75,9.25)]],
        stroke_color=S.YELLOW,stroke_width=2.4,fill_opacity=0)

def metric(x,y,value,caption,col=S.YELLOW):
    v=lab(value,54,col,weight="BOLD")
    t=lab(caption,25,S.GREY,width=5.0)
    return VGroup(v,t).arrange(DOWN,buff=.2).move_to([x,y,0])

def map_frame(p,size=3,origin=(0,0),w=None):
    return VGroup(board(p),grid(p,size,origin),halos(p,w) if w is not None else VGroup(),dots(p))

def cell_demo(n,side=2.5,weight=False):
    b=Square(side_length=side,stroke_color=WEIGHT,stroke_width=2,
             fill_color=WEIGHT,fill_opacity=.10)
    if n==1:
        ps=[ORIGIN]
    else:
        ps=[np.array([x,y,0]) for y in np.linspace(-.82,.82,4) for x in np.linspace(-.77,.77,3)]
    d=VGroup(*[Dot(q,radius=.09,color=grade(7 if n>1 else 1.2)) for q in ps])
    if weight:
        r=VGroup(*[Circle(radius=.39/np.sqrt(n),color=WEIGHT,stroke_width=2).move_to(q) for q in ps])
    else: r=VGroup()
    return VGroup(b,r,d)

class S1_SamplingBias(ExplainerScene):
    def construct(self):
        n=NARRATION["S1_SamplingBias"]; h=head("Did the deposit get richer?")
        p=projection(); b=board(p); d=dots(p); k=legend(p).move_to([-3.35,-3.25,0])
        sparse=VGroup(*[d[i] for i in range(20,N)])
        dense=VGroup(*[d[i] for i in range(20)])
        sparse_mean=float(Z[~CLUSTER].mean())
        val=metric(3.5,1.1,f"{sparse_mean:.2f} g/t","16 widely spaced samples")
        with self.narrate(n[0]):
            self.play(FadeIn(h),Create(b),FadeIn(k))
            self.play(LaggedStart(*[FadeIn(x,scale=1.6) for x in sparse],lag_ratio=.09),run_time=3)
            self.play(FadeIn(val))
        with self.narrate(n[1]):
            self.play(LaggedStart(*[FadeIn(x,scale=1.5) for x in dense],lag_ratio=.06),run_time=3)
            self.play(Transform(val,metric(3.5,1.1,f"{RAW_MEAN:.2f} g/t","36 equally weighted samples")),run_time=1.6)
        ring=ring_cluster(p); share=metric(3.5,-1.2,"55.6%","of all samples in the cluster",S.ORANGE)
        with self.narrate(n[2]):
            self.play(Create(ring),FadeIn(share))
            self.play(Indicate(ring,color=S.YELLOW))
            self.wait(S.PONDER)
        with self.narrate(n[3]):
            self.play(FadeOut(val,share),FadeIn(badge("Same grades",S.BLUE).move_to(RIGHT*3.5+UP*.8)))
            self.play(FadeIn(badge("Different influence",WEIGHT).move_to(RIGHT*3.5+DOWN*.55)))
            self.play(Create(grid(p,3)),run_time=2)

class S2_OneCellOneVote(ExplainerScene):
    def construct(self):
        n=NARRATION["S2_OneCellOneVote"]; h=head("One occupied cell, one vote")
        p=projection(); b=board(p); d=dots(p); g=grid(p,3)
        count=metric(3.5,.9,"15","occupied cells",WEIGHT)
        with self.narrate(n[0]):
            self.play(FadeIn(h,b,d),Create(g),run_time=2)
            self.play(FadeIn(count))
        # Exact cells (1,2) and (3,0) in the origin-zero 3 m grid.
        outlines=VGroup(*[Polygon(*[p(q) for q in coords],color=S.YELLOW,stroke_width=3)
            for coords in [[(3,6),(6,6),(6,9),(3,9)],[(9,0),(12,0),(12,3),(9,3)]]])
        a=cell_demo(12).move_to(LEFT*2.6+UP*.2)
        c=cell_demo(1).move_to(RIGHT*2.6+UP*.2)
        a_title=lab("12 samples",29,S.YELLOW).next_to(a,UP,buff=.26)
        c_title=lab("1 sample",29,S.BLUE).next_to(c,UP,buff=.26)
        with self.narrate(n[1]):
            self.play(Create(outlines))
            self.play(FadeOut(b,d,g,count,outlines),FadeIn(a,c,a_title,c_title),run_time=2)
        ea=eq(r"\frac{1}{15}\times\frac{1}{12}=\frac{1}{180}",WEIGHT,.96).next_to(a,DOWN,buff=.35)
        ec=eq(r"\frac{1}{15}\times1=\frac{1}{15}",WEIGHT,.96).next_to(c,DOWN,buff=.35)
        total=foot("Both cells receive exactly the same total weight",S.YELLOW)
        with self.narrate(n[2]):
            self.play(Transform(a,cell_demo(12,weight=True).move_to(a)),
                      Transform(c,cell_demo(1,weight=True).move_to(c)),run_time=1.8)
            self.play(Write(ea),Write(ec),FadeIn(total),run_time=2)
        new=map_frame(p,3,(0,0),W0)
        with self.narrate(n[3]):
            self.play(FadeOut(a,c,a_title,c_title,ea,ec,total),FadeIn(new),run_time=1.7)
            self.play(FadeIn(metric(3.5,.8,f"{W0@Z:.2f} g/t","Single-origin weighted mean")))
            self.play(FadeIn(at(eq(r"w_i=\frac{1}{N_{\mathrm{occ}}n_i}",WEIGHT,1.0),3.5,-1.15)))

class S3_MoveTheGrid(ExplainerScene):
    def construct(self):
        n=NARRATION["S3_MoveTheGrid"]; h=head("Move the grid, not the samples")
        p=projection(); b=board(p); d=dots(p)
        ox=ValueTracker(0); oy=ValueTracker(0)
        origin=lambda:(ox.get_value(),oy.get_value())
        dynamic=always_redraw(lambda:VGroup(grid(p,3,origin()),halos(p,single(P,3,origin())[0])))
        d.set_z_index(2)
        val=metric(3.6,.8,f"{W0@Z:.2f} g/t","Origin (0.0, 0.0) m")
        with self.narrate(n[0]):
            self.play(FadeIn(h,b,d,dynamic,val))
            self.play(ox.animate.set_value(1.2),run_time=4,rate_func=linear)
            o=origin()
            self.play(Transform(val,metric(3.6,.8,f"{single(P,3,o)[0]@Z:.2f} g/t","Origin (1.2, 0.0) m")))
        with self.narrate(n[1]):
            self.play(ox.animate.set_value(2.4),oy.animate.set_value(1.8),run_time=4,rate_func=linear)
            o=origin()
            self.play(Transform(val,metric(3.6,.8,f"{single(P,3,o)[0]@Z:.2f} g/t","Origin (2.4, 1.8) m")))
        # Heat map shows actual normalized weights from each origin, not arbitrary colour.
        arr=ensemble(3); vmax=float(arr.max())
        matrix=VGroup()
        for row in arr:
            line=VGroup(*[Square(side_length=.105,stroke_width=.15,stroke_color=S.BG,
                fill_color=interpolate_color(ManimColor(S.DIM),ManimColor(WEIGHT),float(v/vmax)),
                fill_opacity=1) for v in row]).arrange(RIGHT,buff=0)
            matrix.add(line)
        matrix.arrange(DOWN,buff=0).move_to(RIGHT*3.45+UP*.2)
        mt=lab("36 samples × 25 origins",24,S.GREY).next_to(matrix,UP,buff=.22)
        with self.narrate(n[2]):
            self.play(FadeOut(val),FadeIn(mt))
            self.play(LaggedStart(*[FadeIn(row,shift=UP*.04) for row in matrix],lag_ratio=.05),run_time=3.5)
            self.play(ox.animate.set_value(.6),oy.animate.set_value(2.4),run_time=2.5)
        with self.narrate(n[3]):
            dynamic.clear_updaters()
            self.play(FadeOut(dynamic),FadeIn(halos(p,W)),FadeOut(matrix,mt),run_time=1.8)
            self.play(FadeIn(metric(3.5,.8,f"{MEAN:.2f} g/t","Average over 25 origins")))
            self.play(FadeIn(at(eq(r"\bar w_i=\frac{1}{25}\sum_{o=1}^{25}w_i^{(o)}",WEIGHT,.82),3.45,-1.1)))

class S4_CellSize(ExplainerScene):
    def construct(self):
        n=NARRATION["S4_CellSize"]; h=head("Cell size changes the answer")
        p=projection(); b=board(p); d=dots(p); d.set_z_index(2)
        gg=grid(p,.25); hh=halos(p,RAW)
        v=metric(3.5,.8,f"{RAW_MEAN:.2f} g/t","0.25 m cells")
        with self.narrate(n[0]):
            self.play(FadeIn(h,b,d,gg,hh,v),run_time=2)
            self.play(Indicate(v,color=S.YELLOW))
        with self.narrate(n[1]):
            for s in [1,2,3]:
                ww=weights(s)
                self.play(Transform(gg,grid(p,s)),Transform(hh,halos(p,ww)),
                    Transform(v,metric(3.5,.8,f"{ww@Z:.2f} g/t",f"{s:g} m · origin-averaged")),run_time=1.4)
        with self.narrate(n[2]):
            for s in [6,12,40]:
                ww=single(P,s,(0,0))[0]
                self.play(Transform(gg,grid(p,s)),Transform(hh,halos(p,ww)),
                    Transform(v,metric(3.5,.8,f"{ww@Z:.2f} g/t",f"{s:g} m · origin zero")),run_time=1.3)
        # Log size axis makes the tiny and very large limits visible together.
        ax=Axes(x_range=[0,8,2],y_range=[2.5,5,.5],x_length=10.5,y_length=4.1,
            tips=False,axis_config={"color":S.GREY,"font_size":20},
            y_axis_config={"include_numbers":True}).move_to(DOWN*.25)
        xf=lambda s:np.log2(s/.25)
        xx=VGroup(*[lab(f"{s:g}",19,S.GREY).next_to(ax.c2p(xf(s),2.5),DOWN,buff=.13)
            for s in [.25,1,4,16,40]])
        xl=lab("Cell size (m) · log scale",22,S.GREY).next_to(xx,DOWN,buff=.18)
        yl=lab("Declustered mean (g/t)",22,S.GREY).next_to(ax,UP,buff=.17)
        raw=DashedLine(ax.c2p(0,RAW_MEAN),ax.c2p(7.5,RAW_MEAN),color=S.ORANGE)
        rawlab=lab("Raw mean",20,S.ORANGE).next_to(raw,UP,buff=.09).align_to(raw,RIGHT)
        coords=[ax.c2p(xf(s),m) for s,m in zip(SIZES,MEANS)]
        curve=VMobject(color=WEIGHT,stroke_width=4).set_points_as_corners(coords)
        points=VGroup(*[Dot(q,radius=.055,color=WEIGHT) for q in coords])
        chosen=Dot(ax.c2p(xf(3),MEAN),radius=.105,color=S.YELLOW)
        with self.narrate(n[3]):
            self.play(FadeOut(b,d,gg,hh,v),Create(ax),FadeIn(xx,xl,yl),Create(raw),FadeIn(rawlab),run_time=1.8)
            self.play(Create(curve),FadeIn(points),run_time=3.5)
            self.play(FadeIn(chosen,scale=1.6),Indicate(chosen,color=S.YELLOW))
            self.play(FadeIn(lab("3 m",21,S.YELLOW).next_to(chosen,UP,buff=.18)))

def mass_bar(fraction,x,y):
    left=Rectangle(width=4.9*fraction,height=.4,stroke_width=0,fill_color=S.YELLOW,fill_opacity=.9)
    right=Rectangle(width=4.9*(1-fraction),height=.4,stroke_width=0,fill_color=S.BLUE,fill_opacity=.9)
    g=VGroup(left,right).arrange(RIGHT,buff=0).move_to([x,y,0])
    return g

def hist_axes():
    a=Axes(x_range=[0,10,2],y_range=[0,.75,.25],x_length=10.5,y_length=4.0,
        tips=False,axis_config={"color":S.GREY,"include_numbers":True,"font_size":20}).move_to(DOWN*.15)
    return a

def hist_rects(ax,vals,col):
    g=VGroup()
    for i,v in enumerate(vals):
        x0,x1=BINS[i],BINS[i+1]
        xmid=(x0+x1)/2
        bottom=ax.c2p(xmid,0)
        height=max(float(np.linalg.norm(ax.c2p(xmid,v)-bottom)),.005)
        width=np.linalg.norm(ax.c2p(x1,0)-ax.c2p(x0,0))*.89
        r=Rectangle(width=width,height=height,stroke_width=1.4,stroke_color=col,
            fill_color=col,fill_opacity=.73)
        r.move_to(bottom,aligned_edge=DOWN)
        g.add(r)
    return g

class S5_Statistics(ExplainerScene):
    def construct(self):
        n=NARRATION["S5_Statistics"]; h=head("The same samples, a different distribution")
        p=projection(); b=board(p); d=dots(p); d.set_z_index(2); g=halos(p,RAW)
        ba=mass_bar(float(RAW[CLUSTER].sum()),3.5,.45)
        v=metric(3.5,1.6,"55.6%","Cluster's share of total weight",S.YELLOW)
        key=at(lab("Gold: cluster    Blue: other samples",22,S.GREY),3.5,-.5)
        with self.narrate(n[0]):
            self.play(FadeIn(h,b,d,g,ba,v,key))
            self.play(Transform(g,halos(p,W)),Transform(ba,mass_bar(float(W[CLUSTER].sum()),3.5,.45)),
                Transform(v,metric(3.5,1.6,"16.0%","Cluster's share of total weight",S.YELLOW)),run_time=3)
        ax=hist_axes(); bars=hist_rects(ax,RAW_HIST,S.ORANGE)
        yl=lab("Probability mass",22,S.GREY).next_to(ax,UP,buff=.15)
        xl=lab("Gold grade (g/t)",22,S.GREY).next_to(ax,DOWN,buff=.22)
        rawline=DashedLine(ax.c2p(RAW_MEAN,0),ax.c2p(RAW_MEAN,.68),color=S.ORANGE,stroke_width=3)
        weightedline=DashedLine(ax.c2p(MEAN,0),ax.c2p(MEAN,.68),color=WEIGHT,stroke_width=3)
        note=at(lab("Equal sample weights",24,S.ORANGE),4.25,2.55)
        with self.narrate(n[1]):
            self.play(FadeOut(b,d,g,ba,v,key),Create(ax),FadeIn(xl,yl,bars,note),Create(rawline),run_time=2)
            self.play(Transform(bars,hist_rects(ax,WEIGHT_HIST,WEIGHT)),Transform(rawline,weightedline),
                Transform(note,at(lab("Declustered weights",24,WEIGHT),4.25,2.55)),run_time=3.5)
        old=metric(-3.35,.5,f"{RAW_MEAN:.2f} g/t","Raw sample mean",S.ORANGE)
        new=metric(3.35,.5,f"{MEAN:.2f} g/t","Declustered mean",WEIGHT)
        arrow=Arrow(LEFT*.65,RIGHT*.65,color=S.YELLOW,buff=0)
        with self.narrate(n[2]):
            self.play(FadeOut(ax,bars,xl,yl,note,rawline),FadeIn(old,new),GrowArrow(arrow),run_time=2)
            self.play(FadeIn(foot("A correction for sampling geometry, not known ground truth")))
        with self.narrate(n[3]):
            self.play(Indicate(old),Indicate(new))
            self.play(FadeIn(at(badge("The goal is representativity, not a lower mean",S.YELLOW,27),0,-1.8)))

def project3(angle=-.62):
    ca,sa=np.cos(angle),np.sin(angle)
    def p(q):
        x,y,z=np.array(q)-2
        a,b=ca*x-sa*y,sa*x+ca*y
        return np.array([-2.1+1.05*a,.05+1.05*(.43*b+.8*z),0])
    return p

def wirecube(p,key,color=WEIGHT):
    x,y,z=2*np.array(key)
    corners=[(x+i*2,y+j*2,z+k*2) for k in [0,1] for j in [0,1] for i in [0,1]]
    edges=[(0,1),(0,2),(1,3),(2,3),(4,5),(4,6),(5,7),(6,7),(0,4),(1,5),(2,6),(3,7)]
    return VGroup(*[Line(p(corners[i]),p(corners[j]),color=color,stroke_width=1.6,stroke_opacity=.8)
        for i,j in edges])

def world3(angle=-.62,weighted=False):
    p=project3(angle)
    cells=VGroup(*[wirecube(p,k) for k in KEYS3])
    d=VGroup(*[Dot(p(q),radius=.09,color=S.YELLOW if i<4 else S.BLUE) for i,q in enumerate(P3)])
    r=VGroup(*[Circle(radius=.45*np.sqrt(w),color=WEIGHT,stroke_width=2).move_to(p(q))
                for q,w in zip(P3,W3)]) if weighted else VGroup()
    return VGroup(cells,r,d)

class S6_ThreeDimensions(ExplainerScene):
    def construct(self):
        n=NARRATION["S6_ThreeDimensions"]; h=head("The same idea works in three dimensions")
        a=world3(); note=metric(3.6,1.0,"4","occupied volumes",WEIGHT)
        with self.narrate(n[0]):
            self.play(FadeIn(h),LaggedStart(*[Create(c) for c in a[0]],lag_ratio=.2),run_time=2.8)
            self.play(FadeIn(a[2],note))
            self.add(a)
            self.play(Transform(a,world3(.20)),run_time=4)
        formulas=VGroup(eq(r"w_{\mathrm{cell}}=\frac14",WEIGHT,1.0),
            eq(r"w_{\mathrm{clustered}}=\frac1{16}",S.YELLOW,.88),
            eq(r"w_{\mathrm{singleton}}=\frac14",S.BLUE,.88)).arrange(DOWN,buff=.45).move_to(RIGHT*3.6)
        with self.narrate(n[1]):
            self.play(Transform(a,world3(.20,True)),FadeOut(note),run_time=1.7)
            self.play(LaggedStart(*[Write(x) for x in formulas],lag_ratio=.2),run_time=2.8)
        bullets=VGroup(*[badge(s,c,25) for s,c in [
            ("Comparable sample support",S.BLUE),("Geological domains",S.YELLOW),
            ("Cell dimensions and origins",WEIGHT),("Sensitivity and validation",S.PURPLE)
        ]]).arrange(DOWN,buff=.25).move_to(RIGHT*3.6)
        with self.narrate(n[2]):
            self.play(FadeOut(formulas),LaggedStart(*[FadeIn(x,shift=UP*.12) for x in bullets],lag_ratio=.2),run_time=3)
        with self.narrate(n[3]):
            self.play(FadeOut(a,bullets,h),run_time=1.2)
            self.play(FadeIn(title_card("Cell declustering","Let spatial coverage inform the statistics")),run_time=1.5)
            self.play(FadeIn(foot("Synthetic illustration · see storyboard for assumptions and sources")))
