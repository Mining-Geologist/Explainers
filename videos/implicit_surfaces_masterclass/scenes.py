"""Landscape, original visual math: model-driven 3D rasterization and Manim equations."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from manim import *
from explainer.components import ExplainerScene, text
from explainer import style as S
from videos.implicit_surfaces_masterclass.model import *
from videos.implicit_surfaces_masterclass.narration import NARRATION
from PIL import Image,ImageDraw,ImageFont
from contextlib import contextmanager
from functools import lru_cache
from math import sin,cos
config.frame_height=8
config.frame_width=128/9
BG=(14,17,23,255)
BLUE=np.array([50.,151.,238.])
GOLD=np.array([252.,182.,62.])
TEAL=np.array([67.,212.,191.])
WHITE=np.array([229.,239.,248.])
DIM=np.array([59.,80.,97.])
NPIX=760
LX=-3.25;RX=3.25
def rgba(c):return tuple(int(x) for x in np.clip(c,0,255))+(255,)
def font(size,bold=False):
    path="/usr/share/fonts/truetype/liberation2/LiberationSans-"+("Bold" if bold else "Regular")+".ttf"
    if not Path(path).exists():path=path.replace("liberation2","liberation")
    return ImageFont.truetype(path,size)
def mono(size):
    path="/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf"
    if not Path(path).exists():path=path.replace("liberation2","liberation")
    return ImageFont.truetype(path,size)
def ink(d,x,y,s,size=34,col=WHITE,bold=False,monospace=False):
    d.text((x,y),str(s),font=mono(size) if monospace else font(size,bold),fill=rgba(col))
def blank():
    return Image.new("RGBA",(NPIX,NPIX),BG)
def project(p,angle=.65,elev=.57,scale=151):
    p=np.asarray(p);x,y,z=np.moveaxis(p,-1,0)
    u=x*cos(angle)-y*sin(angle);q=x*sin(angle)+y*cos(angle)
    return np.stack([NPIX/2+scale*u,NPIX/2-scale*(z*cos(elev)-q*sin(elev)),q*cos(elev)+z*sin(elev)],axis=-1)
def line(d,a,b,col=DIM,width=2):
    d.line([tuple(a[:2]),tuple(b[:2])],fill=rgba(col),width=width)
def dot(d,p,col,r=8):
    x,y=p[:2]
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=BG)
    d.ellipse((x-r,y-r,x+r,y+r),fill=rgba(col))
    d.ellipse((x-r*.52,y-r*.55,x-r*.05,y-r*.08),fill=rgba(np.asarray(col)*.35+150))
def polygon(d,p,col,edge=None):
    d.polygon([tuple(q[:2]) for q in p],fill=rgba(col),outline=None if edge is None else rgba(edge))
def box(d,p,angle,scale=151,col=DIM,width=2):
    q=project(p,angle,scale=scale)
    for a,b in E:line(d,q[a],q[b],col,width)
def cube_world():
    return (C*2-1)*1.4
def fc(v):
    t=min(1.,abs(float(v))/1.2)
    return WHITE*(1-t)+(GOLD if v>0 else BLUE)*t
def sample_image(angle=.65,reveal=1.,query=False,term=0):
    im=blank();d=ImageDraw.Draw(im);box(d,cube_world(),angle)
    count=min(len(P),int(np.ceil(reveal*len(P))))
    pp=project(P,angle)
    if query:
        q=project(Q,angle)
        for i in range(min(term,len(P))):
            line(d,pp[i],q,BLUE*.35 if TERMS[i]<0 else GOLD*.35,1)
    for i in np.argsort(pp[:count,2]):
        dot(d,pp[i],GOLD if D[i]>0 else BLUE,9)
    if query:
        if term>0:line(d,pp[min(term-1,len(P)-1)],q,WHITE,4)
        dot(d,q,TEAL,13)
    return np.array(im)
def mesh_image(angle=.65,res=24,step=None,wire=False,grid=False,points=False):
    m=COARSE if res==12 else FINE
    n=m["n"];visited=n**3 if step is None else min(n**3,max(0,int(step)))
    im=blank();d=ImageDraw.Draw(im)
    if grid:box(d,cube_world(),angle)
    stop=m["prefix"][visited]
    tris=m["tri"][:stop];norm=m["normals"][:stop]
    if stop:
        pp=project(tris,angle)
        light=np.array([-.42*cos(angle)+.55*sin(angle),.42*sin(angle)+.55*cos(angle),.82])
        light/=np.linalg.norm(light)
        nd=np.maximum(0,norm@light);lum=.32+.68*nd
        colors=TEAL[None,:]*lum[:,None]+(nd**22)[:,None]*50+12
        items=[(float(q[:,2].mean()),0,i) for i,q in enumerate(pp)]
        qp=project(P,angle) if points else None
        if points:items.extend((float(q[2]),1,i) for i,q in enumerate(qp))
        for _,kind,i in sorted(items,key=lambda k:k[0]):
            if kind==0:polygon(d,pp[i],colors[i],(33,83,87) if wire else None)
            else:dot(d,qp[i],GOLD if D[i]>0 else BLUE,7)
    elif points:
        for q,v in zip(project(P,angle),D):dot(d,q,GOLD if v>0 else BLUE,7)
    if grid and visited<n**3:
        i=np.array(np.unravel_index(visited,(n,n,n)))
        p=m["grid"][tuple((C+i).T)]
        box(d,p,angle,col=WHITE,width=3)
        vals=m["vals"][tuple((C+i).T)]
        for q,v in zip(project(p,angle),vals):dot(d,q,GOLD if v>0 else BLUE,5)
    return np.array(im)
@lru_cache(maxsize=96)
def slice_data(x):
    a=np.linspace(-1.4,1.4,35);y,z=np.meshgrid(a,a,indexing="ij")
    p=np.stack([np.full_like(y,x),y,z],-1)
    quads=np.stack([p[:-1,:-1],p[1:,:-1],p[1:,1:],p[:-1,1:]],2).reshape(-1,4,3)
    return quads,field(quads.mean(1))
def slice_image(angle=.65,x=0.,points=True):
    im=blank();d=ImageDraw.Draw(im);box(d,cube_world(),angle)
    quads,vals=slice_data(round(x,2));pp=project(quads,angle)
    items=[(q[:,2].mean(),0,i) for i,q in enumerate(pp)]
    qp=project(P,angle)
    if points:items.extend((q[2],1,i) for i,q in enumerate(qp))
    for _,kind,i in sorted(items,key=lambda a:a[0]):
        if kind==0:polygon(d,pp[i],fc(vals[i]))
        else:dot(d,qp[i],GOLD if D[i]>0 else BLUE,6)
    return np.array(im)
def field_scan(step=0,angle=.65):
    m=COARSE;g=m["grid"].reshape(-1,3);v=m["vals"].ravel()
    count=min(len(g),max(0,int(step)));im=blank();d=ImageDraw.Draw(im);box(d,cube_world(),angle)
    # Completed planes are dim; current plane retains the full scalar colors.
    current=min(count//169,12);start=current*169
    pp=project(g[:count],angle)
    for i in np.argsort(pp[:,2]):
        col=fc(v[i]);r=5 if i>=start else 2
        if i<start:col=col*.37
        dot(d,pp[i],col,r)
    if count<len(g):
        q=project(g[count],angle);dot(d,q,TEAL,9)
    return np.array(im)
def scan_panel(step=0,kind="mesh"):
    im=blank();d=ImageDraw.Draw(im)
    if kind=="field":
        m=COARSE;total=m["vals"].size;k=min(total,max(0,int(step)))
        q=m["grid"].reshape(-1,3)[min(k,total-1)];v=m["vals"].ravel()[min(k,total-1)]
        ink(d,25,36,"EVALUATE FIELD",36,TEAL,True)
        ink(d,25,125,f"Nodes: {k:,} / {total:,}",44,WHITE,True)
        ink(d,25,228,"Query location",32,DIM+85,True)
        ink(d,25,280,f"({q[0]:+.2f}, {q[1]:+.2f}, {q[2]:+.2f})",38,WHITE,monospace=True)
        ink(d,25,400,"Computed f(x)",35,DIM+85,True)
        ink(d,25,457,f"{v:+.5f}",65,GOLD if v>=0 else BLUE,True,True)
        d.rounded_rectangle((25,610,735,634),radius=10,fill=rgba(DIM))
        d.rounded_rectangle((25,610,25+max(1,710*k/total),634),radius=10,fill=rgba(TEAL))
        return np.array(im)
    m=COARSE;total=12**3;k=min(total,max(0,int(step)));idx=min(k,total-1)
    ijk=np.unravel_index(idx,(12,12,12));v=m["vals"][tuple((C+np.array(ijk)).T)]
    ink(d,25,22,"MARCHING CUBES",36,TEAL,True)
    ink(d,25,88,f"Cells: {k:,} / {total:,}",42,WHITE,True)
    ink(d,25,151,f"Cell ({ijk[0]}, {ijk[1]}, {ijk[2]})",32,DIM+90,monospace=True)
    mask=int(m["masks"][idx]);ink(d,25,207,f"Case {mask:3d}   {mask:08b}",36,WHITE,monospace=True)
    for i,x in enumerate(v):
        xx=25+(i//4)*362;yy=290+(i%4)*59
        dot(d,(xx+11,yy+19),GOLD if x>0 else BLUE,8)
        ink(d,xx+30,yy,f"{i}: {x:+.3f}",35,WHITE,monospace=True)
    ink(d,25,550,f"Current patch: {m['counts'][idx]} triangles",32,DIM+100,True)
    ink(d,25,620,f"Emitted: {m['prefix'][k]:,}",51,TEAL,True)
    return np.array(im)
def matrix_image(progress=1.):
    im=blank();d=ImageDraw.Draw(im)
    ink(d,28,18,"72 × 72 Gaussian kernel matrix",34,WHITE,True)
    k=min(72,int(np.ceil(72*progress)));cell=9;start=58
    for i in range(k):
        for j in range(72):
            val=K[i,j];c=np.array([16,29,42])*(1-val)+TEAL*val
            x=start+j*cell;y=start+i*cell
            d.rectangle((x,y,x+cell-1,y+cell-1),fill=rgba(c))
    if k<72:d.line((start,start+k*cell,start+72*cell,start+k*cell),fill=rgba(GOLD),width=3)
    ink(d,58,718,f"Computed rows: {k} / 72",28,DIM+90)
    return np.array(im)
def weight_image(progress=1.):
    im=blank();d=ImageDraw.Draw(im)
    ink(d,20,20,"Solved weights",38,WHITE,True)
    center=350;d.line((20,center,740,center),fill=rgba(DIM),width=2)
    count=min(len(W),int(np.ceil(progress*len(W))))
    for i,v in enumerate(W[:count]):
        x=23+i*9.8;y=center-v*(245/max(1.,np.max(np.abs(W))))
        d.rectangle((x,min(center,y),x+7,max(center,y)),fill=rgba(GOLD if v>0 else BLUE))
    ink(d,20,620,f"Max residual  {RES:.2e}",36,TEAL,True,True)
    ink(d,20,680,f"Condition no. {COND:.2e}",32,WHITE,False,True)
    return np.array(im)
def query_panel(step=0):
    k=min(72,max(0,int(step)));i=max(0,k-1)
    im=blank();d=ImageDraw.Draw(im)
    ink(d,22,20,"RUNNING WEIGHTED SUM",34,TEAL,True)
    ink(d,22,92,f"Term {k:02d} / 72",45,WHITE,True)
    if k:
        kval=kernel(Q,P[i]).item()
        ink(d,22,192,f"weight  {W[i]:+.5f}",37,GOLD if W[i]>0 else BLUE,monospace=True)
        ink(d,22,251,f"kernel  {kval:.5f}",37,WHITE,monospace=True)
        ink(d,22,310,f"term    {TERMS[i]:+.5f}",37,WHITE,monospace=True)
    ink(d,22,431,"Accumulated f(x)",35,DIM+100,True)
    ink(d,22,493,f"{PARTIAL[k]:+.6f}",67,GOLD if PARTIAL[k]>=0 else BLUE,True,True)
    d.rounded_rectangle((22,650,738,674),radius=10,fill=rgba(DIM))
    d.rounded_rectangle((22,650,22+max(1,716*k/72),674),radius=10,fill=rgba(TEAL))
    return np.array(im)
def cube_image(angle=.65,mask=64,stage=0):
    im=blank();d=ImageDraw.Draw(im);p=(C*2-1)*.92
    v=np.array([1. if mask&(1<<i) else -3. for i in range(8)])
    q=project(p,angle,scale=240)
    for a,b in E:line(d,q[a],q[b],DIM+50,3)
    if stage>=1:
        for a,b in E:
            if v[a]*v[b]<0:line(d,q[a],q[b],GOLD,5)
    if stage>=2:
        pp=project(patch(p,v),angle,scale=240)
        for t in sorted(pp,key=lambda t:t[:,2].mean()):polygon(d,t,TEAL*.8+25,WHITE*.8)
    if stage>=1:
        for a,b in E:
            if v[a]*v[b]<0:dot(d,project(p[a]-v[a]/(v[b]-v[a])*(p[b]-p[a]),angle,scale=240),WHITE,10)
    for i in np.argsort(q[:,2]):dot(d,q[i],GOLD if v[i]>0 else BLUE,13)
    return np.array(im)
def radial_image(length=1.):
    im=blank();d=ImageDraw.Draw(im)
    x=np.linspace(-2,2,65);xx,yy=np.meshgrid(x,x)
    values=np.exp(-(xx**2+yy**2)/length**2)
    rgb=np.array([16,30,44])[None,None,:]*(1-values[:,:,None])+GOLD[None,None,:]*values[:,:,None]
    tile=Image.fromarray(np.uint8(rgb)).resize((620,620),Image.Resampling.BILINEAR)
    im.paste(tile,(70,70));d=ImageDraw.Draw(im)
    for r in (.5,1.,1.5):
        rr=r*155;d.ellipse((380-rr,380-rr,380+rr,380+rr),outline=rgba(WHITE*.7),width=2)
    dot(d,(380,380),GOLD,11);line(d,(380,380),(535,380),WHITE,3)
    ink(d,80,18,f"Length scale = {length:.2f}",30,WHITE,True)
    return np.array(im)
def implicit_image(level=0.):
    im=blank();d=ImageDraw.Draw(im)
    x=np.linspace(-1.45,1.45,100);xx,yy=np.meshgrid(x,x)
    f=1-xx*xx-yy*yy
    z=np.clip(np.abs(f)/1.2,0,1);rgb=WHITE[None,None,:]*(1-z[:,:,None])+np.where(f[:,:,None]>0,GOLD,BLUE)*z[:,:,None]
    im.paste(Image.fromarray(np.uint8(rgb)).resize((620,620),Image.Resampling.BILINEAR),(70,70))
    d=ImageDraw.Draw(im);line(d,(70,380),(690,380),WHITE*.55,2);line(d,(380,70),(380,690),WHITE*.55,2)
    r=np.sqrt(max(0,1-level))*620/2.9
    d.ellipse((380-r,380-r,380+r,380+r),outline=rgba(WHITE),width=6)
    ink(d,75,15,f"Level = {level:+.2f}",30,WHITE,True)
    return np.array(im)
def square_image(stage=0,ambiguous=False):
    im=blank();d=ImageDraw.Draw(im)
    p=np.array([[160,160],[600,160],[600,600],[160,600]])
    v=np.array([1.,-3.,1.,-3.]) if ambiguous else np.array([1.,-3.,-3.,1.])
    cuts=[]
    for i in range(4):
        j=(i+1)%4;line(d,p[i],p[j],DIM+70,5)
        if v[i]*v[j]<0:
            q=p[i]-v[i]/(v[j]-v[i])*(p[j]-p[i]);cuts.append(q)
            if stage>=1:dot(d,q,WHITE,11)
    if stage>=2:
        if len(cuts)==2:line(d,*cuts,TEAL,8)
        elif stage==2:
            for a,b in ((0,1),(2,3)):line(d,cuts[a],cuts[b],TEAL,8)
        else:
            for a,b in ((0,3),(1,2)):line(d,cuts[a],cuts[b],GOLD,8)
    for i,(q,x) in enumerate(zip(p,v)):
        dot(d,q,GOLD if x>0 else BLUE,15)
        ink(d,q[0]-25,q[1]-63 if i<2 else q[1]+23,f"{x:+.0f}",35,GOLD if x>0 else BLUE,True)
    return np.array(im)
# Landscape composition: consistent title, one diagram per half, captions below.
def lab(s,size=34,col=S.WHITE,w=5.85,bold=False):
    kw={"weight":"BOLD"} if bold else {}
    t=text(str(s),size,col,**kw)
    if t.width>w:t.scale_to_fit_width(w)
    return t
def place(m,x,y):return m.move_to([x,y,0])
def tx(s,x=RX,y=0,size=34,col=S.WHITE,w=5.85,bold=False):
    return place(lab(s,size,col,w,bold),x,y)
def math(s,x=RX,y=0,w=5.85,scale=1.03,col=S.WHITE,h=.76):
    m=MathTex(s,color=col).scale(scale)
    if m.width>w:m.scale_to_fit_width(w)
    if m.height>h:m.scale_to_fit_height(h)
    return place(m,x,y)
def pic(fn,x=LX,w=5.72,**kw):
    return ImageMobject(fn(**kw)).scale_to_fit_width(w).move_to([x,-.05,0])
def replace_pic(scene,img,fn,**kw):
    # Preserve visual location and width for seamless state changes.
    new=ImageMobject(fn(**kw)).scale_to_fit_width(img.width).move_to(img.get_center())
    scene.play(FadeIn(new),run_time=.38);scene.remove(img)
    return new
def animate(scene,img,fn,key,a,b,t,**kw):
    last=[None]
    frames=max(1,int(t*24))
    def step(m,alpha):
        k=round(alpha*frames)
        if k==last[0]:return
        last[0]=k
        value=a+(b-a)*k/frames
        m.pixel_array[:]=fn(**dict(kw,**{key:value}))
    scene.play(UpdateFromAlphaFunc(img,step),run_time=max(.15,t),rate_func=linear)
def paired(scene,a,af,b,bf,key,start,end,t,**kw):
    frames=max(1,int(t*24));last=[None]
    def update(m,alpha):
        k=round(alpha*frames)
        if k==last[0]:return
        last[0]=k;value=start+(end-start)*k/frames
        a.pixel_array[:]=af(**dict(kw,**{key:value}))
        b.pixel_array[:]=bf(**{key:value})
    scene.play(UpdateFromAlphaFunc(a,update),run_time=max(.15,t),rate_func=linear)
def dur(t,leave=.5,cap=30):return max(.5,min(cap,t.get_remaining_duration(-leave)))
def plot_axes(xrange,yrange):
    return Axes(x_range=xrange,y_range=yrange,x_length=5.4,y_length=4.3,
        tips=False,axis_config={"color":S.GREY,"stroke_width":1.8,"include_ticks":True}).move_to([LX,-.12,0])
def curve(ax,x,y,col,width=4):
    return VMobject(color=col,stroke_width=width).set_points_as_corners([ax.c2p(a,b) for a,b in zip(x,y)])
class Chapter(ExplainerScene):
    def heading(self,num,title):
        self.h=tx(title,0,3.26,46,S.WHITE,12.5,True)
        self.tag=tx(f"IMPLICIT SURFACES  /  {num:02d}",-4.95,3.77,19,S.TEAL,3.8,True)
        self.add(self.h,self.tag)
    def title(self,s):
        self.play(Transform(self.h,tx(s,0,3.26,46,S.WHITE,12.5,True)),run_time=.38)
    @contextmanager
    def beat(self,spoken,caption):
        cap=tx(caption,0,-3.48,26,S.WHITE,12.5,True)
        self.add(cap)
        with self.narrate(spoken) as t:yield t
        self.remove(cap)
    def clear_content(self):
        objs=[m for m in self.mobjects if m not in (self.h,self.tag)]
        if objs:self.play(*[FadeOut(m) for m in objs],run_time=.5)
    def audit_layout(self,label=""):
        # Hard fail for overlapping/offscreen visible text, as in the Short gate.
        seen=set();boxes=[]
        for top in self.mobjects:
            for m in top.get_family():
                if id(m) in seen or not isinstance(m,(Text,MathTex)):continue
                seen.add(id(m))
                if not any(x.get_fill_opacity()>.06 for x in m.get_family()):continue
                l,r,b,t=m.get_left()[0],m.get_right()[0],m.get_bottom()[1],m.get_top()[1]
                if l<-6.95 or r>6.95 or b<-3.91 or t>3.98:raise RuntimeError("OFF-FRAME: "+str(getattr(m,"text",getattr(m,"tex_string",""))))
                boxes.append((m,l,r,b,t))
        for i,(a,l,r,b,t) in enumerate(boxes):
            for c,cl,cr,cb,ct in boxes[i+1:]:
                if a in c.get_family() or c in a.get_family():continue
                if min(r,cr)-max(l,cl)>.06 and min(t,ct)-max(b,cb)>.06:
                    raise RuntimeError("OVERLAP: "+str(getattr(a,"text",getattr(a,"tex_string","")))+" / "+str(getattr(c,"text",getattr(c,"tex_string",""))))
    def play(self,*a,**kw):
        result=super().play(*a,**kw);self.audit_layout();return result
class S1_Hook(Chapter):
    def construct(self):
        n=NARRATION["S1_Hook"];self.heading(1,"Can numbers create a surface?")
        img=pic(sample_image,reveal=1.);out=pic(mesh_image,x=RX,res=24,angle=.65)
        with self.beat(n[0],"72 points. No supplied mesh.") as t:
            self.add(img)
            animate(self,img,sample_image,"angle",.65,1.25,2.8,reveal=1.)
            self.play(FadeIn(out),run_time=.65)
            animate(self,out,mesh_image,"angle",.65,2.3,dur(t,cap=8),res=24)
        with self.beat(n[1],"Scattered data → scalar field → mesh") as t:
            out=replace_pic(self,out,slice_image,angle=.65,x=-1.4)
            animate(self,out,slice_image,"x",-1.4,1.4,4.5,angle=.65)
            out=replace_pic(self,out,mesh_image,res=12,step=0,grid=True,wire=True)
            animate(self,out,mesh_image,"step",0,1728,dur(t,cap=7),res=12,grid=True,wire=True)
        with self.beat(n[2],"Signed observations constrain both domains") as t:
            self.play(FadeOut(out),run_time=.45)
            rows=VGroup(tx("Positive domain",RX,1.55,39,S.YELLOW,bold=True),math(r"d_i=+1",RX,.72,col=S.YELLOW),tx("Negative domain",RX,-.3,39,S.BLUE,bold=True),math(r"d_i=-1",RX,-1.15,col=S.BLUE))
            self.play(LaggedStart(*[FadeIn(x) for x in rows],lag_ratio=.2),run_time=1.5)
            animate(self,img,sample_image,"angle",1.25,2.6,dur(t,cap=8),reveal=1.)
class S2_Implicit(Chapter):
    def construct(self):
        n=NARRATION["S2_Implicit"];self.heading(2,"Explicit vs. implicit geometry")
        ax=plot_axes([-1.4,1.4,.5],[-1.4,1.4,.5])
        a=np.linspace(0,2*np.pi,160);circle=curve(ax,np.cos(a),np.sin(a),S.TEAL)
        vertical=Line(ax.c2p(.45,-1.25),ax.c2p(.45,1.25),color=S.YELLOW,stroke_width=3)
        marks=VGroup(*[Dot(ax.c2p(.45,s*np.sqrt(1-.45**2)),color=S.YELLOW) for s in [-1,1]])
        with self.beat(n[0],"One x, two possible y values") as t:
            self.play(Create(ax),Create(circle),run_time=1.5)
            self.play(Create(vertical),FadeIn(marks),run_time=.8)
            self.play(Write(math(r"y=g(x)",RX,1.15)),run_time=.8)
            self.play(Write(math(r"y=\pm\sqrt{1-x^2}",RX,-.2,col=S.TEAL)),run_time=1.)
        with self.beat(n[1],"A scalar field assigns a number everywhere") as t:
            self.play(*[FadeOut(x) for x in list(self.mobjects) if x not in (self.h,self.tag) and not (isinstance(x,Text) and x.get_center()[1]<-3.1)],run_time=.5)
            img=pic(implicit_image,level=0.)
            self.play(FadeIn(img),Write(math(r"f(x,y)=1-x^2-y^2",RX,1.65)),run_time=.9)
            self.play(LaggedStart(*[FadeIn(tx(s,RX,y,32,c)) for s,y,c in [("Inside: f > 0",.55,S.YELLOW),("Boundary: f = 0",-.35,S.WHITE),("Outside: f < 0",-1.25,S.BLUE)]],lag_ratio=.3),run_time=1.4)
        with self.beat(n[2],"An isosurface is a set of equal values") as t:
            animate(self,img,implicit_image,"level",0.,.65,3.6)
            animate(self,img,implicit_image,"level",.65,-.45,3.8)
            animate(self,img,implicit_image,"level",-.45,0.,dur(t,cap=5))
        with self.beat(n[3],"Known values → unknown continuous function") as t:
            img=replace_pic(self,img,sample_image,angle=.65)
            animate(self,img,sample_image,"angle",.65,1.8,dur(t,cap=7))
class S3_Kernels(Chapter):
    def construct(self):
        n=NARRATION["S3_Kernels"];self.heading(3,"Radial basis functions")
        img=pic(radial_image,length=1.)
        with self.beat(n[0],"Radial means distance from a center") as t:
            self.play(FadeIn(img),Write(math(r"r=\|\mathbf{x}-\mathbf{p}\|",RX,1.35)),run_time=1.1)
            self.play(Write(math(r"r=\sqrt{(x-p_x)^2+(y-p_y)^2+(z-p_z)^2}",RX,-.15)),run_time=1.6)
        with self.beat(n[1],"The Gaussian kernel") as t:
            old=[m for m in self.mobjects if isinstance(m,MathTex)]
            self.play(*[FadeOut(m) for m in old],run_time=.4)
            self.play(Write(math(r"\phi(r)=e^{-(r/\ell)^2}",RX,1.7,col=S.YELLOW)),run_time=1.1)
            for y,s in [(.6,r"\phi(0)=1"),(-.3,r"\phi(\ell)=e^{-1}\approx0.368"),(-1.2,r"\phi(2\ell)=e^{-4}\approx0.018")]:
                self.play(Write(math(s,RX,y)),run_time=.85)
        with self.beat(n[2],"Length scale controls the spread") as t:
            animate(self,img,radial_image,"length",1.,.35,3.2)
            animate(self,img,radial_image,"length",.35,1.5,4.)
            animate(self,img,radial_image,"length",1.5,1.,dur(t,cap=5))
        with self.beat(n[3],"Different kernels produce different fields") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.4)
            # Position each label relative to the actual equation bounds, not fixed offsets.
            pairs=[(r"\sqrt{1+(r/\ell)^2}","Multiquadric"),
                   (r"\frac{1}{\sqrt{1+(r/\ell)^2}}","Inverse multiquadric"),
                   (r"r^2\log r","Thin-plate spline")]
            rows=VGroup(*[VGroup(math(eq,scale=1.04,h=.72),lab(name,27,S.GREY)).arrange(DOWN,buff=.22)
                          for eq,name in pairs]).arrange(DOWN,buff=.36).move_to([RX,-.12,0])
            if rows.height>4.95:rows.scale_to_fit_height(4.95)
            self.play(LaggedStart(*[FadeIn(m) for m in rows],lag_ratio=.20),run_time=2.3)
            animate(self,img,radial_image,"length",1.,.6,dur(t,cap=5))
class S4_Solve(Chapter):
    def construct(self):
        n=NARRATION["S4_Solve"];self.heading(4,"Derive the RBF weights")
        ax=plot_axes([-.55,1.55,.5],[-1.85,1.85,1]);x=np.linspace(-.55,1.55,180)
        p=VGroup(Dot(ax.c2p(0,-1),color=S.BLUE),Dot(ax.c2p(1,1),color=S.YELLOW))
        a=curve(ax,x,-np.exp(-x*x),S.BLUE);b=curve(ax,x,np.exp(-(x-1)**2),S.YELLOW)
        bad=curve(ax,x,np.exp(-(x-1)**2)-np.exp(-x*x),S.RED,5)
        with self.beat(n[0],"Two samples, two unknown coefficients") as t:
            self.play(Create(ax),FadeIn(p),run_time=1.)
            self.play(Create(a),Create(b),run_time=1.7)
            f=math(r"f(x)=w_0e^{-x^2}+w_1e^{-(x-1)^2}",RX,1.1)
            self.play(Write(f),run_time=1.2)
            self.play(Write(math(r"f(0)=-1,\quad f(1)=1",RX,-.3,col=S.TEAL)),run_time=1.)
        with self.beat(n[1],"Raw data values are not the weights") as t:
            self.play(Create(bad),run_time=1.4)
            misses=VGroup(*[DashedLine(ax.c2p(i,s),ax.c2p(i,s*(1-A)),color=S.RED,stroke_width=3) for i,s in [(0,-1),(1,1)]])
            self.play(Create(misses),run_time=.85)
            self.play(FadeIn(tx("Overlapping influences",RX,-1.7,32,S.RED,bold=True)),run_time=.6)
        with self.beat(n[2],"Substitute each observation into f") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if m.get_center()[0]>1 and isinstance(m,(Text,MathTex))],run_time=.4)
            e1=math(r"w_0+e^{-1}w_1=-1",RX,1.1)
            e2=math(r"e^{-1}w_0+w_1=1",RX,-.25)
            self.play(Write(e1),run_time=1.2);self.play(Write(e2),run_time=1.2)
            self.play(Indicate(p[0],color=S.BLUE),Indicate(p[1],color=S.YELLOW),run_time=.8)
        with self.beat(n[3],"Use matrix notation and add the equations") as t:
            self.play(FadeOut(e1),FadeOut(e2),run_time=.35)
            matrix=math(r"\begin{bmatrix}1&a\\a&1\end{bmatrix}\begin{bmatrix}w_0\\w_1\end{bmatrix}=\begin{bmatrix}-1\\1\end{bmatrix}",RX,1.3)
            atext=math(r"a=e^{-1}\approx0.368",RX,.0)
            add=math(r"(1+a)(w_0+w_1)=0",RX,-1.15,col=S.TEAL)
            self.play(Write(matrix),run_time=1.6);self.play(Write(atext),run_time=.85);self.play(Write(add),run_time=1.2)
        with self.beat(n[4],"Solve the two equations") as t:
            self.play(FadeOut(matrix),FadeOut(atext),FadeOut(add),run_time=.35)
            r1=math(r"w_0=-w_1",RX,1.65)
            r2=math(r"(1-a)w_1=1",RX,.75)
            r3=math(r"w_1=\frac{1}{1-a}\approx1.582",RX,-.25,col=S.YELLOW)
            r4=math(r"w_0\approx-1.582",RX,-1.55,col=S.BLUE)
            self.play(LaggedStart(*[Write(m) for m in (r1,r2,r3,r4)],lag_ratio=.45),run_time=3.2)
            aa=curve(ax,x,W2[0]*np.exp(-x*x),S.BLUE);bb=curve(ax,x,W2[1]*np.exp(-(x-1)**2),S.YELLOW)
            good=curve(ax,x,W2[0]*np.exp(-x*x)+W2[1]*np.exp(-(x-1)**2),S.TEAL,5)
            self.play(Transform(a,aa),Transform(b,bb),Transform(bad,good),FadeOut(misses),run_time=1.5)
        with self.beat(n[5],"Evaluate the fitted field at any query") as t:
            self.play(*[FadeOut(m) for m in (r1,r2,r3,r4)],run_time=.4)
            v=V2.sum();dotq=Dot(ax.c2p(.25,v),color=S.WHITE,radius=.09)
            qline=DashedLine(ax.c2p(.25,0),ax.c2p(.25,v),color=S.WHITE)
            self.play(Create(qline),GrowFromCenter(dotq),run_time=.7)
            q1=math(r"f(0.25)=w_0e^{-0.25^2}+w_1e^{-0.75^2}",RX,1.45)
            q2=math(r"\approx-1.486+0.901",RX,.25)
            q3=math(r"\approx-0.585",RX,-.9,col=S.BLUE)
            self.play(Write(q1),Write(q2),run_time=1.5);self.play(Write(q3),run_time=.8)
            self.play(dotq.animate.move_to(ax.c2p(.5,0)),FadeOut(qline),run_time=1.3)
            self.play(Flash(ax.c2p(.5,0),color=S.TEAL),run_time=.8)
class S5_General(Chapter):
    def construct(self):
        n=NARRATION["S5_General"];self.heading(5,"Generalize to any number of samples")
        img=pic(sample_image,angle=.65)
        self.add(img)
        with self.beat(n[0],"A sum of weighted radial basis functions") as t:
            f=math(r"f(\mathbf{x})=\sum_{j=1}^{n}w_j\phi(\|\mathbf{x}-\mathbf{p}_j\|)",RX,1.1)
            self.play(Write(f),run_time=1.8)
            self.play(Write(math(r"f(\mathbf{p}_i)=d_i",RX,-.4,col=S.TEAL)),run_time=1.)
            animate(self,img,sample_image,"angle",.65,1.6,dur(t,cap=6))
        with self.beat(n[1],"Each matrix entry is a pairwise influence") as t:
            img=replace_pic(self,img,matrix_image,progress=0.)
            animate(self,img,matrix_image,"progress",0,1,4.2)
            self.play(Write(math(r"K_{ij}=\phi(\|\mathbf{p}_i-\mathbf{p}_j\|)",RX,-1.6)),run_time=1.15)
        with self.beat(n[2],"Solve a linear system; do not invert K explicitly") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.4)
            self.play(Write(math(r"K\mathbf{w}=\mathbf{d}",RX,1.2,col=S.TEAL,scale=1.45)),run_time=1.)
            img=replace_pic(self,img,weight_image,progress=0.)
            animate(self,img,weight_image,"progress",0,1,4.)
            self.play(FadeIn(tx("Numerical conditioning matters",RX,-.45,32,S.YELLOW,bold=True)),run_time=.65)
        with self.beat(n[3],"Regularization can relax exact fitting") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if (isinstance(m,MathTex) or isinstance(m,Text) and m.get_center()[0]>1)],run_time=.35)
            reg=math(r"(K+\lambda I)\mathbf{w}=\mathbf{d}",RX,1.2,col=S.TEAL,scale=1.2)
            self.play(Write(reg),run_time=1.1)
            self.play(Write(math(r"\lambda=0:\ \text{exact fit}",RX,.05)),run_time=.85)
            self.play(Write(math(r"\lambda>0:\ \text{smoothing}",RX,-1.15)),run_time=.85)
            img=replace_pic(self,img,radial_image,length=.5)
            animate(self,img,radial_image,"length",.5,1.45,dur(t,cap=6))
        with self.beat(n[4],"Optional polynomial trend and side conditions") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.35)
            self.play(Write(math(r"f(\mathbf{x})=\sum_jw_j\phi(r_j)+p(\mathbf{x})",RX,1.6)),run_time=1.4)
            self.play(Write(math(r"\begin{bmatrix}K+\lambda I&P\\P^T&0\end{bmatrix}\begin{bmatrix}\mathbf{w}\\\mathbf{b}\end{bmatrix}=\begin{bmatrix}\mathbf{d}\\0\end{bmatrix}",RX,.05)),run_time=1.6)
            self.play(FadeIn(tx("P contains polynomial basis values",RX,-1.5,30,S.GREY)),run_time=.6)
        with self.beat(n[5],"More data is not the same as finer sampling") as t:
            img=replace_pic(self,img,sample_image,angle=.65)
            animate(self,img,sample_image,"angle",.65,2.5,dur(t,cap=9))
class S6_Squares(Chapter):
    def construct(self):
        n=NARRATION["S6_Squares"];self.heading(6,"From a field to a contour")
        img=pic(square_image,stage=0);self.add(img)
        with self.beat(n[0],"Opposite signs imply a crossing for a continuous field") as t:
            img=replace_pic(self,img,square_image,stage=1)
            self.play(Write(math(r"f_a>0,\quad f_b<0",RX,1.1)),run_time=1.1)
            self.play(Write(math(r"\exists\,\mathbf{x}:\ f(\mathbf{x})=0",RX,-.25,col=S.TEAL)),run_time=1.3)
        with self.beat(n[1],"Linear interpolation locates the zero") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.35)
            self.play(Write(math(r"f(t)=f_a+t(f_b-f_a)",RX,1.65)),run_time=1.)
            self.play(Write(math(r"0=1+t(-3-1)",RX,.45)),run_time=.85)
            self.play(Write(math(r"t=\frac14",RX,-.85,col=S.YELLOW,scale=1.45)),run_time=1.1)
        with self.beat(n[2],"Interpolate the coordinate, not just the value") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.35)
            self.play(Write(math(r"t=\frac{c-f_a}{f_b-f_a}",RX,1.15)),run_time=1.3)
            self.play(Write(math(r"\mathbf{v}=\mathbf{a}+t(\mathbf{b}-\mathbf{a})",RX,-.35,col=S.TEAL)),run_time=1.2)
        with self.beat(n[3],"Join edge crossings into segments") as t:
            img=replace_pic(self,img,square_image,stage=2)
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.35)
            out=pic(implicit_image,x=RX,level=0.)
            self.play(FadeIn(out),run_time=.6)
            animate(self,out,implicit_image,"level",0.,.5,3.)
            animate(self,out,implicit_image,"level",.5,0.,dur(t,cap=5))
class S7_Cubes(Chapter):
    def construct(self):
        n=NARRATION["S7_Cubes"];self.heading(7,"Marching Cubes")
        img=pic(cube_image,mask=0,stage=0);self.add(img)
        with self.beat(n[0],"Eight corners, twelve edges, six faces") as t:
            self.play(Write(math(r"2^8=256",RX,1.35,col=S.YELLOW,scale=1.5)),run_time=1.)
            self.play(FadeIn(tx("Possible sign patterns",RX,.1,34,S.WHITE)),run_time=.5)
            animate(self,img,cube_image,"angle",.65,1.7,dur(t,cap=7),mask=0,stage=0)
        with self.beat(n[1],"One inside corner → one triangle") as t:
            img=replace_pic(self,img,cube_image,angle=1.7,mask=64,stage=1)
            img=replace_pic(self,img,cube_image,angle=1.7,mask=64,stage=2)
            self.play(FadeIn(tx("3 crossings → 1 triangle",RX,-1.25,34,S.TEAL,bold=True)),run_time=.6)
            animate(self,img,cube_image,"angle",1.7,3.1,dur(t,cap=8),mask=64,stage=2)
        with self.beat(n[2],"Two adjacent inside corners → two triangles") as t:
            img=replace_pic(self,img,cube_image,angle=3.1,mask=192,stage=2)
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,Text) and m.get_center()[0]>1 and m.get_center()[1]<-1],run_time=.35)
            self.play(FadeIn(tx("4 crossings → 2 triangles",RX,-1.25,34,S.TEAL,bold=True)),run_time=.6)
            animate(self,img,cube_image,"angle",3.1,4.5,dur(t,cap=7),mask=192,stage=2)
        with self.beat(n[3],"Binary case index chooses connectivity") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex) or isinstance(m,Text) and m.get_center()[0]>1],run_time=.4)
            self.play(Write(math(r"b_i=\begin{cases}1&f_i>c\\0&f_i\le c\end{cases}",RX,1.3)),run_time=1.2)
            self.play(Write(math(r"\mathrm{case}=\sum_{i=0}^7 2^i b_i",RX,-.3)),run_time=1.1)
            self.play(Write(math(r"2^6+2^7=192",RX,-1.65,col=S.YELLOW)),run_time=.9)
            animate(self,img,cube_image,"angle",4.5,5.6,dur(t,cap=6),mask=192,stage=2)
        with self.beat(n[4],"Ambiguous cases need consistent decisions") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,MathTex)],run_time=.35)
            img=replace_pic(self,img,square_image,stage=2,ambiguous=True)
            out=pic(square_image,x=RX,stage=3,ambiguous=True)
            self.play(FadeIn(out),run_time=.6)
            self.play(Create(SurroundingRectangle(img,color=S.TEAL,buff=.04,stroke_width=2)),Create(SurroundingRectangle(out,color=S.YELLOW,buff=.04,stroke_width=2)),run_time=.6)
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,SurroundingRectangle)],run_time=.45)
            self.wait(1.)
            self.play(FadeOut(out),run_time=.35)
            bil=math(r"g(u,v)=a(1-u)(1-v)+bu(1-v)+cuv+d(1-u)v",RX,.9,w=5.75)
            self.play(Write(bil),run_time=1.5)
            self.play(Write(math(r"Q=ac-bd",RX,-.5,col=S.YELLOW)),run_time=.9)
            self.play(FadeIn(tx("Face decider; interior cases also matter",RX,-1.8,27,S.GREY)),run_time=.6)
        with self.beat(n[5],"Normals describe local surface orientation") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if (isinstance(m,MathTex) or isinstance(m,Text) and m.get_center()[0]>1)],run_time=.35)
            img=replace_pic(self,img,mesh_image,res=12,wire=True,angle=.65)
            self.play(Write(math(r"\mathbf{n}\propto(\mathbf{v}_1-\mathbf{v}_0)\times(\mathbf{v}_2-\mathbf{v}_0)",RX,1.1)),run_time=1.2)
            self.play(Write(math(r"\nabla f=\left(\frac{\partial f}{\partial x},\frac{\partial f}{\partial y},\frac{\partial f}{\partial z}\right)",RX,-.4)),run_time=1.4)
            animate(self,img,mesh_image,"angle",.65,2.1,dur(t,cap=7),res=12,wire=True)
class S8_LiveFit(Chapter):
    def construct(self):
        n=NARRATION["S8_LiveFit"];self.heading(8,"Live RBF reconstruction")
        img=pic(sample_image,reveal=0.)
        with self.beat(n[0],"Actual signed samples") as t:
            self.add(img)
            self.play(FadeIn(tx("16 positive samples",RX,1.35,38,S.YELLOW,bold=True)),FadeIn(tx("56 negative samples",RX,.15,38,S.BLUE,bold=True)),run_time=.65)
            animate(self,img,sample_image,"reveal",0,1,3.4,angle=.65)
            animate(self,img,sample_image,"angle",.65,2.2,dur(t,cap=7),reveal=1.)
        with self.beat(n[1],"Build the actual kernel matrix row by row") as t:
            self.play(*[FadeOut(m) for m in self.mobjects if isinstance(m,Text) and m.get_center()[0]>1],run_time=.35)
            out=pic(matrix_image,x=RX,progress=0.)
            self.play(FadeIn(out),run_time=.45)
            animate(self,out,matrix_image,"progress",0,1,dur(t,cap=13))
        with self.beat(n[2],"Solve K w = d and verify the residual") as t:
            out=replace_pic(self,out,weight_image,progress=0.)
            animate(self,out,weight_image,"progress",0,1,4.)
            animate(self,img,sample_image,"angle",2.2,.65,dur(t,cap=9),reveal=1.)
        with self.beat(n[3],"Evaluate one query: every contribution is real") as t:
            img=replace_pic(self,img,sample_image,angle=.65,query=True,term=0)
            out=replace_pic(self,out,query_panel,step=0)
            paired(self,img,lambda step:sample_image(angle=.65,query=True,term=int(step)),out,query_panel,"step",0,72,dur(t,cap=18))
        with self.beat(n[4],"Evaluate 2,197 grid nodes") as t:
            img=replace_pic(self,img,field_scan,step=0)
            out=replace_pic(self,out,scan_panel,step=0,kind="field")
            paired(self,img,field_scan,out,lambda step:scan_panel(step=step,kind="field"),"step",0,2197,dur(t,cap=16))
        with self.beat(n[5],"The continuous field is ready for meshing") as t:
            img=replace_pic(self,img,slice_image,angle=.65,x=-1.4,points=True)
            self.play(FadeOut(out),run_time=.4)
            self.play(Write(math(r"f(\mathbf{x})=\sum_jw_j\phi(r_j)",RX,1.1)),run_time=1.1)
            self.play(FadeIn(tx("Gold > 0    Blue < 0",RX,-.4,32,S.WHITE)),run_time=.6)
            animate(self,img,slice_image,"x",-1.4,1.4,dur(t,cap=12),angle=.65,points=True)
class S9_LiveMesh(Chapter):
    def construct(self):
        n=NARRATION["S9_LiveMesh"];self.heading(9,"Live marching cubes traversal")
        img=pic(mesh_image,res=12,step=0,wire=True,grid=True)
        out=pic(scan_panel,x=RX,step=0)
        self.add(img,out)
        af=lambda step:mesh_image(res=12,step=step,wire=True,grid=True,angle=.65)
        with self.beat(n[0],"Read every cell in lexicographic order") as t:
            paired(self,img,af,out,scan_panel,"step",0,FIRST,dur(t,cap=12))
        with self.beat(n[1],"Inspect the first actual intersected cell") as t:
            self.wait(1.2)
            paired(self,img,af,out,scan_panel,"step",FIRST,FIRST+5,4.8)
            self.wait(max(.2,min(3.,t.get_remaining_duration(-.2))))
        with self.beat(n[2],"Only intersected cells emit triangles") as t:
            paired(self,img,af,out,scan_panel,"step",FIRST+5,1728,dur(t,cap=23))
        with self.beat(n[3],"452 triangles; every edge has two incident faces") as t:
            self.play(FadeOut(out),run_time=.4)
            img=replace_pic(self,img,mesh_image,res=12,wire=True,grid=False,angle=.65)
            stats=VGroup(tx("12 × 12 × 12 cubes",RX,1.4,37,S.WHITE,bold=True),tx("452 triangles",RX,.3,52,S.TEAL,bold=True),math(r"V-E+F=0",RX,-1.0,col=S.YELLOW))
            self.play(LaggedStart(*[FadeIn(m) for m in stats],lag_ratio=.25),run_time=1.25)
            animate(self,img,mesh_image,"angle",.65,2.15,dur(t,cap=9),res=12,wire=True)
        with self.beat(n[4],"Same fitted field; finer grid") as t:
            fine=pic(mesh_image,x=RX,w=5.42,res=24,angle=2.15,wire=True)
            self.play(img.animate.scale_to_fit_width(5.42),run_time=.3)
            self.play(*[FadeOut(m) for m in stats],FadeIn(fine),run_time=.65)
            # Keep both meshes side by side for the resolution comparison.
            self.play(FadeIn(tx("452 triangles",LX,-2.93,26,S.WHITE,bold=True)),FadeIn(tx("1,816 triangles",RX,-2.93,26,S.TEAL,bold=True)),run_time=.6)
            frames=max(1,int(dur(t,cap=8)*24));last=[None]
            def update(m,alpha):
                k=round(alpha*frames)
                if k==last[0]:return
                last[0]=k;a=2.15+1.3*k/frames
                img.pixel_array[:]=mesh_image(angle=a,res=12,wire=True)
                fine.pixel_array[:]=mesh_image(angle=a,res=24,wire=True)
            self.play(UpdateFromAlphaFunc(img,update),run_time=frames/24,rate_func=linear)
        with self.beat(n[5],"Scattered points → RBF → field → mesh") as t:
            self.play(FadeOut(img),*[FadeOut(m) for m in self.mobjects if isinstance(m,Text) and -3.2<m.get_center()[1]<-2.7],run_time=.45)
            fine=replace_pic(self,fine,mesh_image,res=24,angle=3.45,wire=False,points=False)
            steps=VGroup(tx("01  Signed observations",LX,1.65,32,S.YELLOW,bold=True),tx("02  Solve RBF weights",LX,.65,32,S.WHITE,bold=True),tx("03  Sample scalar field",LX,-.35,32,S.WHITE,bold=True),tx("04  Extract zero surface",LX,-1.35,32,S.TEAL,bold=True))
            self.play(LaggedStart(*[FadeIn(m,shift=RIGHT*.1) for m in steps],lag_ratio=.2),run_time=1.5)
            animate(self,fine,mesh_image,"angle",3.45,6.2,dur(t,cap=16),res=24,wire=False)
        with self.beat(n[6],"Mesh resolution is not reconstruction accuracy") as t:
            self.play(*[FadeOut(m) for m in steps],run_time=.45)
            summary=VGroup(tx("The field is the model.",LX,1.15,40,S.WHITE,bold=True),tx("The mesh is its approximation.",LX,.15,34,S.TEAL,bold=True),math(r"\{\mathbf{x}:f(\mathbf{x})=0\}",LX,-1.2,col=S.YELLOW,scale=1.2))
            self.play(LaggedStart(*[FadeIn(m) for m in summary],lag_ratio=.3),run_time=1.4)
            animate(self,fine,mesh_image,"angle",6.2,9.8,dur(t,cap=16),res=24,wire=False)
