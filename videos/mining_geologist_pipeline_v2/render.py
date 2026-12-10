"""Native 4K60 silent geoscience visualization; all geometry and values from model.py."""
import argparse,subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import model as m
import mine as mn
from io import BytesIO
from matplotlib.mathtext import math_to_image
from matplotlib import rc_context
from matplotlib.font_manager import FontProperties
W,H=1920,1080
S=2;FPS=60
CHAPTERS=[["Raw drillhole database",24],["Minimum curvature desurvey",85],["Lithology intervals",32],["Topography and cover model",56],["Intrusion contacts",30],["Spheroidal RBF field evaluation",65],["Marching cubes",55],["Assay domain clipping",30],["Length-weighted compositing",60],["Block discretization",32],["Experimental variogram",55],["Ordinary block kriging",90],["Estimated block model",26],["Swath plot validation",48],["Pit optimization",65],["Bench-by-bench mining",110]]
TOTAL=sum(x[1] for x in CHAPTERS)
BG=(12,18,25);PANEL=(18,28,38);DIM=(60,83,99);WHITE=(235,242,246);MUTED=(156,177,190);CYAN=(71,212,205);GOLD=(248,193,77);BLUE=(70,147,222)
LC={"Cover":(194,175,132),"Host rock":(98,137,151),"Intrusion":(220,129,88)}
PAL=np.array([[34,65,120],[34,134,154],[94,187,142],[236,213,82],[244,132,60],[207,51,75]])
def clip(x):return max(0.,min(1.,float(x)))
def ease(x):x=clip(x);return x*x*(3-2*x)
def col(c,a=255):return tuple(int(x) for x in np.clip(c,0,255))+(int(a),)
def gc(g):
    x=clip(g/m.GRADE_MAX)*(len(PAL)-1);i=min(int(x),len(PAL)-2)
    return PAL[i]*(1-x+i)+PAL[i+1]*(x-i)
def fc(v):
    t=clip(abs(v));return np.array(WHITE)*(1-t)+np.array(GOLD if v>0 else BLUE)*t
@lru_cache(None)
def font(n,b=False,mono=False):
    name="LiberationMono-Regular.ttf" if mono else "LiberationSans-"+("Bold" if b else "Regular")+".ttf"
    p=Path("/usr/share/fonts/truetype/liberation2")/name
    if not p.exists():p=Path("/usr/share/fonts/truetype/liberation")/name
    if not mono:p=Path("/usr/share/fonts/truetype/dejavu")/("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")
    return ImageFont.truetype(str(p),round(n*S))
def xy(p):return tuple(round(float(v)*S) for v in p[:2])
class Canvas:
    def __init__(self,k,t):
        self.im=Image.new("RGB",(W*S,H*S),BG);self.d=ImageDraw.Draw(self.im,"RGBA")
        self.vp=None
        if k:
            self.vp=object.__new__(Canvas);self.vp.im=Image.new("RGB",(W*S,H*S),BG);self.vp.d=ImageDraw.Draw(self.vp.im,"RGBA");self.vp.vp=None
        self.text(48,29,"MINING GEOLOGIST",25,CYAN,True)
        self.text(1872,34,"SYNTHETIC MODEL  /  SI UNITS",20,MUTED,anchor="ra")
        self.text(48,76,CHAPTERS[k][0],48,WHITE,True,maxw=1450)
        self.text(1872,88,f"{k+1:02d} / {len(CHAPTERS):02d}",32,GOLD,True,anchor="ra")
        self.line([(48,145),(1872,145)],DIM)
        if k:self.rect((1306,168,1872,986),PANEL,r=12)
        p=(sum(d for _,d in CHAPTERS[:k])+t*CHAPTERS[k][1])/TOTAL
        self.rect((48,1053,1872,1060),DIM,r=3);self.rect((48,1053,48+1824*p,1060),CYAN,r=3)
    def text(self,x,y,s,n=26,c=WHITE,b=False,anchor="la",maxw=515,mono=False):
        s=str(s);f=font(n,b,mono)
        while self.d.textlength(s,font=f)>maxw*S and n>12:n-=1;f=font(n,b,mono)
        self.d.text(xy((x,y)),s,font=f,fill=col(c),anchor=anchor)
    def line(self,p,c=DIM,w=1,a=255):
        if len(p)>1:self.d.line([xy(x) for x in p],fill=col(c,a),width=max(1,round(w*S)),joint="curve")
    def rect(self,b,c,a=255,r=0):
        q=tuple(round(float(x)*S) for x in b)
        if r:self.d.rounded_rectangle(q,radius=r*S,fill=col(c,a))
        else:self.d.rectangle(q,fill=col(c,a))
    def poly(self,p,c,a=255,edge=None):
        self.d.polygon([xy(x) for x in p],fill=col(c,a),outline=None if edge is None else col(edge,a))
    def dot(self,p,r,c,a=255):
        x,y=p[:2];self.d.ellipse(tuple(round(z*S) for z in (x-r,y-r,x+r,y+r)),fill=col(c,a))
        if r>=5:self.d.ellipse(tuple(round(z*S) for z in (x-r*.5,y-r*.55,x-r*.07,y-r*.10)),fill=col(WHITE,a))
    def metric(self,y,name,value,unit=""):
        self.text(1340,y,name,21,MUTED,True);self.text(1340,y+32,value,43,CYAN,True)
        if unit:self.text(1850,y+52,unit,19,MUTED,anchor="ra")
    def note(self,y,s,c=MUTED,n=25):self.text(1340,y,s,n,c)
    def eq(self,y,s):self.note(y,s,WHITE,29)
    def tex(self,y,s,size=26):
        im=equation(s,size,S);self.im.paste(im,xy((1340,y)),im)
    def finish(self):
        if self.vp is not None:
            region=(48*S,168*S,1288*S,986*S)
            self.im.paste(self.vp.im.crop(region),region[:2])
        return self.im
    def footer(self,s):self.text(48,1008,s,25,WHITE,True,maxw=1770)
    def bar(self,t,y=938):
        self.rect((1340,y,1850,y+9),DIM,r=4);self.rect((1340,y,1340+max(1,510*clip(t)),y+9),CYAN,r=4)
    def grade(self):
        self.note(902,"Au (g/t)",WHITE,20)
        for i in range(90):self.rect((1340+i*510/90,931,1340+(i+1)*510/90,944),gc(m.GRADE_MAX*i/89))
        self.text(1340,950,"0.0",18,MUTED);self.text(1850,950,f"{m.GRADE_MAX:.2f}+",18,MUTED,anchor="ra")
class View:
    def __init__(self,c,a=.62,e=.35,center=(0,0,-105),scale=2.2,cx=650,cy=566):
        self.c=c.vp if getattr(c,"vp",None) is not None and cx<1300 else c;self.center=np.array(center);self.scale=scale;self.cx=cx;self.cy=cy
        ca,sa=np.cos(a),np.sin(a);ce,se=np.cos(e),np.sin(e)
        self.R=np.array([[ca,-sa,0],[-sa*se,-ca*se,ce],[sa*ce,ca*ce,se]])
    def p(self,x):
        q=(np.asarray(x)-self.center)@self.R.T
        return np.stack([self.cx+self.scale*q[...,0],self.cy-self.scale*q[...,1],q[...,2]],-1)
    def path(self,p,c,w=2,a=255,tube=False):
        q=self.p(p)
        if tube:
            self.c.line(q,np.array(c)*.42,w+2,a)
            self.c.line(q,c,w,a)
            self.c.line(q+[-w*.16,-w*.16,0],np.array(c)*.65+65,max(1,w*.22),a)
        else:self.c.line(q,c,w,a)
    def dots(self,p,cs,r=5,a=255):
        if len(p)==0:return
        q=self.p(p)
        for j in np.argsort(q[:,2]):self.c.dot(q[j],r,cs[j],a)
    def box(self,lo,hi,c=DIM,w=1,a=100):
        q=self.p(lo+m.CUBE*(hi-lo))
        for i,j in m.EDGES:self.c.line([q[i],q[j]],c,w,a)
    def grid(self):
        self.box(m.LOW,m.HIGH)
        for x in range(-150,151,50):self.path([[x,-125,12],[x,125,12]],DIM,1,65)
        for y in range(-100,101,50):self.path([[-150,y,12],[150,y,12]],DIM,1,65)
        q=self.p([[0,0,0],[23,0,0],[0,23,0],[0,0,23]]);q[:,:2]+=[105-q[0,0],922-q[0,1]]
        for p,c,s in zip(q[1:],[(232,110,100),CYAN,BLUE],["E","N","Z"]):
            self.c.line([q[0],p],c,2.5);self.c.text(p[0],p[1],s,17,c,True,anchor="mm")
    def mesh(self,n=None,a=255,wire=False):
        n=len(m.TRI) if n is None else int(m.PREFIX[np.clip(int(n),0,m.NCELLS)])
        if not n:return
        q=self.p(m.TRI[:n]);light=np.array([-.4,.6,.8]);light/=np.linalg.norm(light)
        shade=.28+.72*np.maximum(0,m.NORMALS[:n]@light)
        for j in np.argsort(q[:,:,2].mean(1)):self.c.poly(q[j],np.array(CYAN)*shade[j]+15,a,(31,82,86) if wire else None)
    def blocks(self,p,g=None,a=255,wire=False):
        if len(p)==0:return
        q=self.p(p[:,None,:]+(m.CUBE-.5)*m.BS*.975)
        if wire:
            for u in q:
                for i,j in m.EDGES:self.c.line([u[i],u[j]],DIM,.75,a)
            return
        f=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[3,7,6,2],[0,4,7,3],[1,2,6,5]])
        no=np.array([[0,0,-1],[0,0,1],[0,-1,0],[0,1,0],[-1,0,0],[1,0,0]])
        vis=np.flatnonzero(no@self.R[2]>0);pp=q[:,f[vis],:];depth=pp[:,:,:,2].mean(2)
        base=np.tile([77,128,139],(len(p),1)) if g is None else np.array([gc(x) for x in g])
        shades=np.array([.68,1.,.68,.84,.75,.90])[vis]
        for i in np.argsort(depth.ravel()):
            j,k=np.unravel_index(i,depth.shape);self.c.poly(pp[j,k],base[j]*shades[k],a,(25,45,54))
    def cell(self,i):
        j=np.array(np.unravel_index(int(np.clip(i,0,m.NCELLS-1)),tuple(m.NGRID)))
        p=m.GRID[tuple((j+m.CUBE).T)];f=m.F[tuple((j+m.CUBE).T)]
        q=self.p(p)
        for a,b in m.EDGES:self.c.line([q[a],q[b]],GOLD,2)
        for a,z in zip(q,f):self.c.dot(a,3,fc(z))
        return p,f
@lru_cache(maxsize=128)
def equation(expr,size,scale):
    buf=BytesIO()
    with rc_context({"savefig.transparent":True}):
        math_to_image("$"+expr+"$",buf,prop=FontProperties(size=size),dpi=72*scale,format="png",color="#ebf2f6")
    buf.seek(0);im=Image.open(buf).convert("RGBA")
    # Matplotlib can emit an opaque white background depending on rcParams.
    a=np.asarray(im).copy()
    if np.all(a[0,0,:3]>240) and a[0,0,3]>240:
        mask=np.min(a[:,:,:3],axis=2)
        a[:,:,3]=np.where(mask>=250,0,255);im=Image.fromarray(a)
    if im.width>510*scale:im=im.resize((510*scale,max(1,round(im.height*510*scale/im.width))),Image.Resampling.LANCZOS)
    return im
def cam(c,k,t,center=(0,0,-105),scale=2.2,e=None):
    sec=sum(d for _,d in CHAPTERS[:k])+t*CHAPTERS[k][1]
    return View(c,.62+.0105*sec,.38+.065*np.sin(sec*.021) if e is None else e,center,scale)
def lerp(a,b,p):return np.asarray(a)*(1-p)+np.asarray(b)*p
def surface(v,quads,color,alpha=255,wire=False):
    if len(quads)==0:return
    q=v.p(quads);norm=np.cross(quads[:,1]-quads[:,0],quads[:,2]-quads[:,0])
    norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-9)
    light=np.array([-.4,.6,.8]);light/=np.linalg.norm(light)
    shade=.44+.56*np.abs(norm@light)
    for j in np.argsort(q[:,:,2].mean(1)):v.c.poly(q[j],np.array(color)*shade[j]+10,alpha,DIM if wire else None)
def collars(v,ids=None,r=6):
    ids=list(range(len(m.HOLES))) if ids is None else ids
    v.dots([m.HOLES[i].collar for i in ids],[GOLD]*len(ids),r)
def arrow(v,a,b,c=GOLD):
    q=v.p([a,b]);v.c.line(q,c,3.5)
    d=q[1,:2]-q[0,:2];d/=max(np.linalg.norm(d),1e-9);n=np.array([-d[1],d[0]])
    v.c.poly([q[1,:2],q[1,:2]-12*d+5*n,q[1,:2]-12*d-5*n],c)
def desurvey2(c,t):
    h=m.H;origin=np.array([0.,0.,-105.])
    if t<.12:
        f=ease((t-.035)/.085);v=cam(c,1,t,lerp(origin,h.collar-[0,0,10],f),2.2+2.9*f)
        v.grid();collars(v)
        c.metric(200,"Collar points",str(len(m.HOLES)));c.note(340,"X, Y, Z and maximum measured depth")
        c.note(450,"No paths calculated yet",GOLD);c.footer("All collars loaded first — zoom to "+h.name);return
    if t<.22:
        v=cam(c,1,t,h.collar-[0,0,10],5.1);collars(v,[m.FOCUS],8)
        arrow(v,h.collar,h.collar+26*h.u[0],CYAN);arrow(v,h.collar,h.collar+26*h.u[1],GOLD)
        c.metric(200,"First station",f"{m.MD[0]:.0f} m");c.note(340,f"Azimuth {h.az[0]:.2f}°");c.note(384,f"Dip {h.dip[0]:.2f}°")
        c.note(480,"Next survey orientation",GOLD);c.note(525,f"Azimuth {h.az[1]:.2f}°");c.note(568,f"Dip {h.dip[1]:.2f}°")
        c.tex(675,r"\mathbf{u}=(\sin A\cos D,\cos A\cos D,\sin D)")
        c.footer("Both orientations at known collar; next station position is still unknown");return
    if t<.61:
        d=240*ease((t-.22)/.39);j=min(len(m.MD)-2,max(0,np.searchsorted(m.MD,d,side="right")-1))
        tip=h.at(d);v=cam(c,1,t,tip,5.1);start=max(0.,d-95)
        v.path(h.at(np.linspace(start,d,max(2,int(d-start)+1))),CYAN,6)
        used=(m.MD<=d)&(m.MD>=start);v.dots(h.xyz[used],[GOLD]*sum(used),7)
        for z in np.flatnonzero(used):
            q=v.p(h.xyz[z]);v.c.text(q[0]+15,q[1]-18,f"{m.MD[z]:.0f} m",20,GOLD,True)
            arrow(v,h.xyz[z],h.xyz[z]+16*h.u[z],GOLD)
        f=(d-m.MD[j])/(m.MD[j+1]-m.MD[j]);b=h.beta[j]
        u=h.u[j] if b<1e-7 else (np.sin((1-f)*b)*h.u[j]+np.sin(f*b)*h.u[j+1])/np.sin(b)
        arrow(v,tip,tip+20*u,CYAN);v.dots([tip],[WHITE],8)
    elif t<.72:
        f=ease((t-.61)/.11);d=240.;j=len(m.MD)-2
        v=cam(c,1,t,lerp(h.at(240),origin,f),5.1-2.9*f);collars(v);v.path(h.trace,CYAN,4)
    else:
        order=[i for i in range(len(m.HOLES)) if i!=m.FOCUS];p=clip((t-.72)/.28)*len(order)
        n=min(len(order)-1,int(p));f=1. if p>=len(order) else p-n;h=m.HOLES[order[n]];d=240*f
        j=min(len(m.MD)-2,max(0,np.searchsorted(m.MD,d,side="right")-1))
        v=cam(c,1,t);v.grid();collars(v);v.path(m.H.trace,CYAN,3)
        for i in order[:n]:v.path(m.HOLES[i].trace,CYAN,3)
        v.path(h.at(np.linspace(0,d,max(2,int(d)+1))),CYAN,5);v.dots([h.at(d)],[WHITE],7)
    c.note(200,h.name+" / active survey segment",CYAN)
    c.tex(244,r"\beta=\cos^{-1}(\mathbf{u}_1\cdot\mathbf{u}_2)")
    c.tex(300,r"RF=\frac{2\tan(\beta/2)}{\beta}")
    c.tex(374,r"\Delta\mathbf{r}=\frac{\Delta MD}{2}RF(\mathbf{u}_1+\mathbf{u}_2)")
    c.note(444,f"MD {m.MD[j]:.0f} → {m.MD[j+1]:.0f} m");c.note(482,f"Azimuth {h.az[j]:.2f}° → {h.az[j+1]:.2f}°");c.note(520,f"Dip {h.dip[j]:.2f}° → {h.dip[j+1]:.2f}°")
    c.metric(565,"Dogleg angle",f"{np.rad2deg(h.beta[j]):.4f}","deg");c.metric(660,"Ratio factor",f"{h.rf[j]:.6f}")
    for i,l in enumerate("XYZ"):c.note(765+i*43,f"{l} = {h.at(d)[i]:+.3f} m",WHITE)
    c.bar(d/240);c.footer("Minimum curvature — actual integrated arc; camera follows calculated tip")
TOPQ=mn.surface_quads(mn.TOP);BOTQ=mn.surface_quads(mn.BOT)
def cover2(c,t):
    v=cam(c,3,t);v.grid()
    if t<.21:
        surface(v,TOPQ[:int(ease(t/.21)*len(TOPQ))],(105,153,110),210,True);holes(v,110);collars(v)
        c.metric(200,"Synthetic topography","DTM");c.note(342,"Collar elevations lie on terrain")
    elif t<.42:
        surface(v,TOPQ,(105,153,110),90);holes(v,110)
        n=int(ease((t-.21)/.21)*len(mn.COVER_CONTACT));v.dots(mn.COVER_CONTACT[:n],[GOLD]*n,8)
        c.metric(200,"Base-of-cover contacts",f"{n} / {len(mn.COVER_CONTACT)}");c.note(342,"Desurveyed cover interval endpoints")
    elif t<.67:
        surface(v,TOPQ,(105,153,110),50);holes(v,75);v.dots(mn.COVER_CONTACT,[GOLD]*len(mn.COVER_CONTACT),6)
        n=int(ease((t-.42)/.25)*len(BOTQ));surface(v,BOTQ[:n],LC["Cover"],230,True)
        c.metric(200,"Surface patches",f"{n} / {len(BOTQ)}");c.tex(351,r"z(x,y)=\bar z+\sum_i w_iS_m(r_i)")
        c.note(425,"Spheroidal RBF fitted to cover contacts")
    else:
        f=ease((t-.67)/.19);a=int(220-174*ease((t-.86)/.14))
        surface(v,mn.HOST,(87,132,153),int(a*f));surface(v,mn.COVER,LC["Cover"],a);holes(v,85)
        c.metric(200,"Closed geological volumes","2");c.note(342,"Cover",LC["Cover"],30);c.note(398,"Host rock (before intrusion)",(108,172,196),29)
        c.note(506,"Terrain above; cover surface splits box");c.note(582,"Host / cover made transparent for intrusion")
    c.bar(t);c.footer("Topography → cover contact interpolation → separate closed geological volumes")
GRIDPTS=m.GRID.reshape(-1,3);GRIDVAL=m.F.ravel()
POSIDX=np.flatnonzero(GRIDVAL>0);NEGIDX=np.flatnonzero(GRIDVAL<=0)[::23]
DEMO_NODE=int(np.argmin(np.linalg.norm(GRIDPTS-m.Q,axis=1)))
DEMO_TERMS=m.kernel(GRIDPTS[DEMO_NODE],m.P,m.L).ravel()*m.W
DEMO_SUM=np.r_[-1.,-1+np.cumsum(DEMO_TERMS)]
assert abs(DEMO_SUM[-1]-GRIDVAL[DEMO_NODE])<1e-8
def rbf2(c,t):
    v=cam(c,5,t);v.grid();surface(v,TOPQ,(105,153,110),24);v.dots(m.P,[fc(z) for z in m.D],3,110)
    c.tex(200,r"S_m(x)=1-\lambda_m x,\quad x\leq x^*")
    c.tex(247,r"S_m(x)=\frac{(1+x^2)^{-m/2}}{c_m},\quad x>x^*")
    c.tex(316,r"x=\kappa_m r/R,\quad f(\mathbf{x})=-1+\sum_i w_iS_m(x_i)")
    c.note(371,f"Order {m.SPH_ORDER} / range {m.L:.0f} m / smoothing {m.SMOOTH:.0e}",MUTED,21)
    if t<.37:
        n=int(ease(t/.37)*len(m.P));i=max(0,n-1);p=GRIDPTS[DEMO_NODE]
        for j in range(max(0,n-12),n):v.path([m.P[j],p],GOLD if DEMO_TERMS[j]>0 else BLUE,1.5,120)
        if n:v.path([m.P[i],p],WHITE,3)
        v.dots([p],[GOLD if DEMO_SUM[n]>0 else BLUE],11)
        c.metric(420,"One actual grid node",f"{DEMO_SUM[n]:+.6f}");c.note(529,f"Term {n:,} / {len(m.P):,}",CYAN)
        c.note(578,f"Weight {m.W[i]:+.6f}",WHITE);c.note(624,f"Kernel {m.kernel(p,m.P[i],m.L).item():.6f}",WHITE);c.note(669,f"Contribution {DEMO_TERMS[i]:+.6f}",WHITE)
        c.note(760,f"Node X {p[0]:.1f} / Y {p[1]:.1f} / Z {p[2]:.1f}")
        c.note(816,"Positive = intrusion; negative = host",GOLD if DEMO_SUM[n]>0 else BLUE);c.bar(n/len(m.P))
    else:
        n=min(len(GRIDPTS),int(ease((t-.37)/.63)*len(GRIDPTS)));idx=min(n,len(GRIDPTS)-1)
        plane=int(np.prod(m.F.shape[1:]));base=idx//plane*plane
        done=POSIDX[POSIDX<base];neg=NEGIDX[NEGIDX<base];recent=np.arange(base,n)
        if len(done):v.dots(GRIDPTS[done],np.repeat([GOLD],len(done),axis=0),2.1,140)
        if len(neg):v.dots(GRIDPTS[neg],np.repeat([BLUE],len(neg),axis=0),1.5,42)
        if len(recent):v.dots(GRIDPTS[recent],[fc(z) for z in GRIDVAL[recent]],2.6,210)
        v.dots([GRIDPTS[idx]],[WHITE],7)
        c.metric(420,"Grid nodes evaluated",f"{n:,} / {len(GRIDPTS):,}");c.metric(535,"Current f(x)",f"{GRIDVAL[idx]:+.5f}")
        c.note(643,"Domain: "+("Intrusion" if GRIDVAL[idx]>0 else "Host"),GOLD if GRIDVAL[idx]>0 else BLUE,30)
        for j,name in enumerate("XYZ"):c.note(713+40*j,f"{name} = {GRIDPTS[idx,j]:+.2f} m",WHITE)
        c.note(858,f"Fitting residual: {m.RES:.2e}");c.bar(n/len(GRIDPTS))
    c.footer("Numerical spheroidal field evaluation — grid-node values and domain classification")
def comp2(c,t):
    rows=[r for r in COMP if r[0]==m.DEMO_I and r[1]>=m.DEMO_LO-1e-5 and r[2]<=m.DEMO_HI+1e-5]
    if t<.72:
        j=min(len(rows)-1,int(ease(t/.72)*len(rows)));i,a,b,g,p,path=rows[j];h=m.HOLES[i]
        z=ease(t/.10)*ease((.72-t)/.12);v=cam(c,8,t,lerp([0,0,-105],p,z),2.2+14*z)
        raw=[r for r in m.CLIPPED if r[0]==i and r[2]>a-13 and r[1]<b+13]
        for _,l,u,value in raw:v.path(h.path(max(l,a-13),min(u,b+13),.6),gc(value),14,220,True)
        v.path(path,GOLD,5,255);v.dots([h.at(a),h.at(b)],[WHITE,WHITE],8);v.dots([p],[gc(g)],10)
        for _,l,u,value in raw:
            q=v.p(h.at((max(l,a-13)+min(u,b+13))/2));v.c.text(q[0]+26,q[1]-12,f"{value:.2f}",22,gc(value),True,maxw=100)
        c.note(200,m.NAMES[i]+f" / MD {a:.2f}–{b:.2f} m",CYAN);c.tex(250,r"Z_c=\frac{\sum_i L_iZ_i}{\sum_i L_i}",34)
        c.note(353,"Actual overlapping sample lengths",WHITE);x=1340
        for n,(_,l,u,value) in enumerate([r for r in raw if r[2]>a and r[1]<b]):
            length=min(u,b)-max(l,a);c.note(408+n*47,f"{length:.3f} m × {value:.3f} g/t",WHITE)
            width=510*length/(b-a);c.rect((x,843,x+width,875),gc(value));x+=width
        c.metric(700,"Weighted composite",f"{g:.3f}","g/t");c.note(901,f"Support length: {b-a:.3f} m")
    else:
        v=cam(c,8,t);v.grid();v.mesh(a=35);n=int(ease((t-.72)/.28)*len(COMP));intervals(v,COMP[:n],a=85,w=7);v.dots(m.CP[:n],[gc(g) for g in m.CG[:n]],6)
        c.metric(200,"Composites",f"{n} / {len(COMP)}");c.metric(310,"Full 5 m supports",str(m.GOOD.sum()));c.metric(420,"Residual intervals",str((~m.GOOD).sum()))
        c.tex(565,r"Z_c=\frac{\sum_i L_iZ_i}{\sum_i L_i}");c.note(676,"Only full supports used for estimation");c.grade()
    c.footer("Zoom into irregular assay supports → weighted compositing → colored midpoint samples")
def matrix_panel(c,A,b,sol,shown):
    n=len(A);dx=32;dy=32;x0=1340;y0=351
    c.note(300,"Actual semivariance matrix, RHS and weights",WHITE,18)
    for i in range(min(n,shown)):
        for j in range(n):
            x=x0+j*dx;y=y0+i*dy
            if i==n-1 or j==n-1:c.rect((x,y,x+dx-2,y+dy-2),(27,63,65))
            elif i==j:c.rect((x,y,x+dx-2,y+dy-2),(36,46,58))
            c.text(x+dx/2,y+dy/2,f"{A[i,j]:.2f}",13,WHITE,anchor="mm",maxw=dx-3,mono=True)
        c.text(x0+n*dx+18,y0+i*dy+dy/2,f"{b[i]:.2f}",13,GOLD,anchor="mm",maxw=33,mono=True)
        c.text(x0+n*dx+54,y0+i*dy+dy/2,f"{sol[i]:+.2f}",13,CYAN,anchor="mm",maxw=36,mono=True)
    c.text(x0+n*dx+18,y0-20,"RHS",13,GOLD,anchor="mm");c.text(x0+n*dx+54,y0-20,"w/μ",13,CYAN,anchor="mm")
KORDER=np.r_[m.TARGET,np.delete(np.arange(len(m.BC)),m.TARGET)]
def krige2(c,t):
    nblocks=len(KORDER);progress=0 if t<.38 else clip((t-.38)/.62)*nblocks
    done=min(nblocks,int(progress));i=int(KORDER[min(done,nblocks-1)])
    center=m.BC[i];ix,A,b,sol=m.SYSTEMS[i];w=sol[:-1]
    zoom=ease(t/.10)*ease((.43-t)/.08);v=cam(c,11,t,lerp([0,0,-105],center,zoom),2.2+2.6*zoom)
    v.grid();v.mesh(a=22)
    if done:v.blocks(m.BC[KORDER[:done]],m.BGR[KORDER[:done]])
    if t<.38:v.blocks(m.BC,a=28)
    if done<nblocks:v.box(center-m.BS/2,center+m.BS/2,GOLD,3,255)
    n=len(ix) if t>=.38 else int(ease(t/.13)*len(ix));v.dots(center+m.OFF,[WHITE]*len(m.OFF),3.5)
    for j in range(n):
        v.path([m.EP[ix[j]],center],CYAN if w[j]>=0 else BLUE,1.5,165);v.dots([m.EP[ix[j]]],[gc(m.EG[ix[j]])],5)
    c.tex(200,r"\Gamma\mathbf{w}+\mu\mathbf{1}=\bar{\gamma}_V")
    c.tex(254,r"\sum_iw_i=1,\qquad Z^*=\sum_iw_iZ_i")
    matrix_panel(c,A,b,sol,len(A) if t>=.38 else int(ease((t-.12)/.20)*len(A)))
    c.note(800,f"Block {i+1} / {nblocks} | estimated: {done}",CYAN,20)
    c.note(834,f"Σw = {w.sum():.6f}   Z* = {m.BGR[i]:.4f} g/t",WHITE,20)
    c.note(868,f"Variance = {m.BVAR[i]:.5f} (g/t)²",WHITE,20);c.note(901,"8 support nodes / max 3 samples per hole",MUTED,18);c.bar(done/nblocks,947)
    c.footer("Real block-by-block estimation — numeric matrices, RHS, solved weights and grade")
def swath2(c,t):
    axis=min(2,int(t*3));f=clip(t*3-axis);rows=mn.SWATH[axis]
    v=cam(c,13,t,m.BC.mean(0),2.9);v.blocks(m.BC,m.BGR,a=120)
    j=min(11,int(ease(f)*12));x=rows[j,0];d=np.diff(rows[:,0]).mean()
    mask=np.abs(m.BC[:,axis]-x)<=d/2;v.blocks(m.BC[mask],m.BGR[mask])
    mask=np.abs(m.EP[:,axis]-x)<=d/2;v.dots(m.EP[mask],[gc(g) for g in m.EG[mask]],6)
    c.metric(200,"Swath direction","XYZ"[axis]);c.note(310,"Composite vs. block mean grade (g/t)",WHITE,21)
    x0,y0=1390,742;ww,hh=432,340;ymax=max(np.nanmax(rows[:,[2,4]]),.01)*1.15
    for y in np.linspace(0,ymax,5):
        yp=y0-hh*y/ymax;c.line([(x0,yp),(x0+ww,yp)],DIM);c.text(x0-8,yp,f"{y:.2f}",15,MUTED,anchor="rm")
    c.line([(x0,y0-hh),(x0,y0),(x0+ww,y0)],MUTED)
    for column,color in [(2,GOLD),(4,CYAN)]:
        pts=[]
        for q in range(j+1):
            if not np.isfinite(rows[q,column]):c.line(pts,color,3);pts=[];continue
            p=(x0+ww*q/11,y0-hh*rows[q,column]/ymax);pts.append(p);c.dot(p,4,color)
        c.line(pts,color,3)
    c.note(783,"● Composite mean",GOLD,20);c.note(819,"● Block mean",CYAN,20)
    c.note(857,f"{'XYZ'[axis]} = {x:+.1f} m / {int(rows[j,1])} samples / {int(rows[j,3])} blocks",WHITE,19);c.bar(f)
    c.footer("Swath analysis along X, Y and Z — actual binned data and block means")
PITMID=mn.PIT.mean(0)
PITKEYS=sorted(mn.nodes);PITCAND=np.array([mn.center(k) for k in PITKEYS])
def terrain(v,n):
    q,active,w=mn.pit_surface(n)
    faces=np.concatenate([q,w]);colors=np.concatenate([np.where(active[:,None],np.array([182,150,106]),np.array([100,151,108])),np.tile([170,134,93],(len(w),1))])
    pp=v.p(faces);normal=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-9)
    light=np.array([-.4,.6,.8]);light/=np.linalg.norm(light);shade=.55+.45*np.abs(normal@light)
    for j in np.argsort(pp[:,:,2].mean(1)):v.c.poly(pp[j],colors[j]*shade[j],255,DIM if j>=len(q) or active[j] else None)
def pit2(c,t):
    v=cam(c,14,t,lerp([0,0,-105],PITMID,ease(t/.2)),2.2-.7*ease(t/.2),e=.52)
    if t<.30:
        v.blocks(m.BC,m.BGR);n=int(ease(t/.30)*len(PITCAND));p=PITCAND[:n]
        if n:
            v.box(p.min(0)-m.BS/2,p.max(0)+m.BS/2,DIM,1.5,220);v.blocks(p[::max(1,len(p)//350)],a=55,wire=True)
        c.metric(200,"Optimization candidates",f"{n:,} / {len(PITCAND):,}");c.note(335,"Ore + waste and slope prerequisites")
    elif t<.56:
        v.blocks(m.BC,m.BGR);n=int(ease((t-.30)/.26)*mn.N);step=max(1,n//1200)
        v.blocks(mn.PIT[:n:step],mn.PG[:n:step],a=130)
        c.metric(200,"Selected pit blocks",f"{n:,} / {mn.N:,}");c.note(335,"Maximum closure solved by minimum cut",WHITE)
    else:
        n=int(ease((t-.56)/.44)*mn.N);terrain(v,n)
        c.metric(200,"Optimized pit blocks",f"{mn.N:,}");c.note(330,"Pit surface joined to synthetic terrain",WHITE)
    c.tex(402,r"V_b=T_b[\max(0,g_bRP-C_p)-C_m]",23)
    c.note(465,f"Price {mn.PRICE:.0f} CAD/g / recovery {mn.RECOVERY:.0%}",WHITE,20);c.note(503,f"Mining {mn.MINE:.0f} / processing {mn.PROCESS:.0f} CAD/t",WHITE,20)
    c.note(540,"Five upward prerequisites / nominal 45° axes",MUTED,20)
    c.metric(609,"Undiscounted pit value",f"{mn.PVAL.sum()/1e6:.2f} M","CAD")
    c.metric(732,"Waste : ore",f"{mn.CUMWASTE[-1]/mn.CUMORE[-1]:.2f} : 1")
    c.note(854,"Illustrative economics — not a mine design",GOLD,20);c.bar(t)
    c.footer("Actual maximum-closure pit optimization — no manual shell; no production schedule")
def mining2(c,t):
    n=min(mn.N,int(clip(t/.93)*mn.N));v=cam(c,15,t,PITMID,1.54,e=.60);terrain(v,n)
    if n<mn.N:
        q=mn.PIT[n];v.box(q-m.BS/2,q+m.BS/2,GOLD,3,255);v.dots([q],[gc(mn.PG[n]) if mn.ISORE[n] else MUTED],7)
        c.note(320,"Current block: "+("ORE" if mn.ISORE[n] else "WASTE"),GOLD if mn.ISORE[n] else MUTED,28)
        c.note(374,f"Bench Z {q[2]:+.0f} m / grade {mn.PG[n]:.3f} g/t",WHITE,20)
    else:c.note(320,"Final optimized pit",CYAN,30)
    c.metric(200,"Blocks extracted",f"{n:,} / {mn.N:,}")
    c.metric(438,"Cumulative ore",f"{mn.CUMORE[n]/1e6:.3f}","Mt");c.metric(542,"Cumulative waste",f"{mn.CUMWASTE[n]/1e6:.3f}","Mt")
    c.metric(647,"Contained Au",f"{mn.CUMMETAL[n]/1000:,.1f}","kg");c.metric(755,"Cumulative value",f"{mn.CUMVAL[n]/1e6:,.2f} M","CAD")
    c.note(868,"Bench-down order, slope precedences satisfied",WHITE,19);c.bar(n/mn.N,946)
    c.footer("Sequential mining of actual ore and waste blocks — synthetic demonstration")
GEO=[(i,a,b,l,m.HOLES[i].path(a,b,2)) for i,a,b,l in m.GEO]
ASSAY=[(i,a,b,g,m.HOLES[i].path(a,b,2)) for i,a,b,g in m.ASSAYS]
CLIP=[(i,a,b,g,m.HOLES[i].path(a,b,2)) for i,a,b,g in m.CLIPPED]
COMP=[(i,a,b,g,p,m.HOLES[i].path(a,b,2)) for i,a,b,g,p in m.COMP]
def holes(v,a=110):
    for h in m.HOLES:v.path(h.trace[::3],MUTED,1.5,a)
def intervals(v,rows,geo=False,a=255,w=8):
    if not rows:return
    d=v.p(np.array([r[-1].mean(0) for r in rows]))[:,2]
    for j in np.argsort(d):
        r=rows[j];v.path(r[-1],LC[r[3]] if geo else gc(r[3]),w,a,True)
def table(c,x,y,title,heads,rows,total,name):
    w=896;h=372;cw=(w-40)/len(heads)
    c.rect((x,y,x+w,y+h),PANEL,r=12);c.text(x+20,y+18,title,29,CYAN,True)
    c.text(x+w-20,y+24,f"{total:,} rows",20,MUTED,anchor="ra")
    for j,s in enumerate(heads):c.text(x+20+j*cw,y+74,s,20,MUTED,True,maxw=cw-12)
    for i,r in enumerate(rows[:6]):
        yy=y+112+i*40
        if r[0]==name:c.rect((x+12,yy-4,x+w-12,yy+30),(30,65,69),r=4)
        for j,a in enumerate(r):c.text(x+20+j*cw,yy,f"{a:.2f}" if isinstance(a,(float,np.floating)) else a,22,WHITE,maxw=cw-12,mono=True)
def data(c,t):
    name=m.NAMES[min(len(m.NAMES)-1,int(t*len(m.NAMES)))]
    co=sorted(m.COLLARS,key=lambda r:r[0]!=name);su=[r for r in m.SURVEYS if r[0]==name]
    ge=sorted([(m.NAMES[i],a,b,l) for i,a,b,l in m.GEO],key=lambda r:r[0]!=name)
    aa=sorted([(m.NAMES[i],a,b,g) for i,a,b,g in m.ASSAYS],key=lambda r:r[0]!=name)
    table(c,48,175,"COLLAR",["HoleID","X","Y","Z","Max depth"],co,len(co),name)
    table(c,976,175,"SURVEY",["HoleID","MD","Azimuth","Dip"],su,len(m.SURVEYS),name)
    table(c,48,570,"GEOLOGY",["HoleID","From","To","Lithology"],ge,len(ge),name)
    table(c,976,570,"ASSAY",["HoleID","From","To","Au g/t"],aa,len(aa),name)
    c.footer("Four linked tables  /  selected HoleID: "+name)
def frame(k,t):
    c=Canvas(k,t);v=cam(c,k,t)
    if k==0:data(c,t);return c.finish()
    if k==1:desurvey2(c,t)
    elif k==2:
        v.grid();holes(v);n=int(ease(t/.72)*len(GEO))
        if t<.72:intervals(v,GEO[:n],True,w=10)
        else:
            intervals(v,[r for r in GEO if r[3]!="Intrusion"],True,a=220,w=9)
            intervals(v,[r for r in GEO if r[3]=="Intrusion"],True,w=12)
        c.metric(200,"Lithology intervals",f"{n} / {len(GEO)}")
        c.note(338,"Lithology filter",WHITE,29)
        for i,l in enumerate(m.LITH):
            y=409+i*105;c.rect((1340,y,1372,y+32),LC[l]);c.text(1390,y,l,29,WHITE if t<.72 or l=="Intrusion" else DIM,True)
            c.text(1850,y,sum(r[3]==l for r in GEO),26,MUTED,anchor="ra")
        c.metric(752,"Logged domains","3");c.bar(t);c.footer("Lithology intervals along desurveyed traces")
    elif k==3:cover2(c,t)
    elif k==4:
        v.grid();surface(v,mn.HOST,(87,132,153),24);surface(v,mn.COVER,LC["Cover"],32);holes(v,75);intervals(v,[r for r in GEO if r[3]=="Intrusion"],True,a=125,w=12)
        n=int(ease(t/.45)*len(m.CONTACT));q=int(ease((t-.40)/.60)*len(m.P))
        if n:v.dots([r[2] for r in m.CONTACT[:n]],[WHITE]*n,7)
        v.dots(m.P[:q],[fc(z) for z in m.D[:q]],4,180)
        c.metric(200,"Contacts",f"{n} / {len(m.CONTACT)}");c.metric(310,"Constraints",f"{q} / {len(m.P)}")
        for j,(co,s) in enumerate([(WHITE,"0   contact"),(GOLD,"+   intrusion"),(BLUE,"−   host / exterior")]):
            yy=480+j*80;c.dot((1352,yy+13),9,co);c.text(1375,yy,s,30,co,True)
        c.note(777,"Negative exterior anchors constrain closure");c.note(825,"Synthetic boundary assumption",GOLD);c.bar(t)
        c.footer("Contact locations and signed constraints from logged intervals")
    elif k==5:rbf2(c,t)
    elif k==6:
        v.grid()
        if t<.18:n=int(ease(t/.18)*m.FIRST)
        elif t<.32:n=m.FIRST+int(ease((t-.18)/.14)*5)
        else:n=int(m.FIRST+5+ease((t-.32)/.68)*(m.NCELLS-m.FIRST-5))
        v.mesh(n,wire=True)
        c.metric(200,"Cells visited",f"{n:,} / {m.NCELLS:,}");c.metric(308,"Triangles emitted",f"{m.PREFIX[n]:,} / {len(m.TRI):,}")
        c.tex(438,r"t=\frac{-f_a}{f_b-f_a}");c.tex(503,r"\mathbf{v}=\mathbf{a}+t(\mathbf{b}-\mathbf{a})")
        if n<m.NCELLS:
            p,f=v.cell(n);u=View(c,.72,.44,p.mean(0),20,1595,655);q=u.p(p)
            for a,b in m.EDGES:
                c.line([q[a],q[b]],GOLD if f[a]*f[b]<0 else MUTED,2)
                if f[a]*f[b]<0:c.dot(u.p(p[a]-f[a]/(f[b]-f[a])*(p[b]-p[a])),4,WHITE)
            for tri in u.p(m.TRI[m.PREFIX[n]:m.PREFIX[n+1]]):c.poly(tri,CYAN,160)
            for j,z in enumerate(f):c.dot(q[j],5,fc(z));c.text(q[j,0]+8,q[j,1]-9,j,15,WHITE,True)
            mask=sum(1<<i for i,z in enumerate(f) if z>0);c.note(791,f"Case {mask:03d} / {mask:08b}",CYAN)
            for j,z in enumerate(f):c.text(1340+j//4*260,829+j%4*24,f"{j}: {z:+.3f}",18,fc(z),mono=True)
        else:c.metric(570,"Surface validation","Watertight")
        c.bar(n/m.NCELLS);c.footer("Marching cubes  /  replay of actual extracted triangles in grid order")
    elif k==7:
        v.grid();v.mesh(a=int(220-165*ease(t/.32)))
        intervals(v,ASSAY[:int(ease((t-.13)/.42)*len(ASSAY))],a=int(210-170*ease((t-.60)/.4)),w=6)
        n=int(ease((t-.60)/.40)*len(CLIP));intervals(v,CLIP[:n],w=8)
        c.metric(200,"Original assays",f"{len(ASSAY):,}");c.metric(310,"Clipped intervals",f"{n:,} / {len(CLIP):,}")
        c.note(447,"Intersect 1 m curved-path segments with mesh");c.note(493,"Split intervals at entry / exit")
        c.metric(580,"Total length inside intrusion",f"{sum(b-a for _,a,b in m.RUNS):,.1f}","m");c.grade()
        c.footer("Transparent solid → assays inside the selected domain")
    elif k==8:comp2(c,t)
    elif k==9:
        v.grid();v.mesh(a=40)
        if t<.42:v.blocks(m.CAND[:int(ease(t/.42)*len(m.CAND))],a=60,wire=True)
        else:v.blocks(m.BC[:int(ease((t-.42)/.58)*len(m.BC))],a=210)
        c.metric(200,"Parent block dimensions",f"{m.BS:.0f} × {m.BS:.0f} × {m.BS:.0f}","m");c.metric(310,"Candidate blocks",f"{len(m.CAND):,}");c.metric(420,"Selected blocks",f"{len(m.BC):,}")
        c.note(580,"Centroid inside extracted mesh");c.note(630,"Full parent-block support");c.note(680,"No subblocking or partial-volume correction",GOLD);c.note(756,"8 discretization points per block");c.bar(t)
        c.footer("Discretize the intrusion into parent blocks")
    elif k==10:
        v.grid();v.mesh(a=25);v.dots(m.EP,[gc(g) for g in m.EG],5,220)
        n=int(ease(t/.72)*len(m.PA));j=min(len(m.PA)-1,max(0,n-1))
        if n:
            a,b=m.PA[j],m.PB[j];v.path([m.EP[a],m.EP[b]],GOLD,3);v.dots([m.EP[a],m.EP[b]],[WHITE,GOLD],9)
        c.tex(200,r"\gamma(h)=\frac{1}{2N(h)}\sum_i[Z(x_i)-Z(x_i+h)]^2",24);c.note(267,"Omnidirectional / 12 m lag bins");c.note(296,f"Pairs: {n:,} / {len(m.PA):,}");c.note(336,f"h = {m.DIST[j]:.2f} m    Δ²/2 = {m.DIFF[j]:.4f}")
        b=m.BINS[:n];p=np.bincount(b,minlength=m.NBINS);lag=np.divide(np.bincount(b,weights=m.DIST[:n],minlength=m.NBINS),p,out=np.zeros(m.NBINS),where=p>0);ex=np.divide(np.bincount(b,weights=m.DIFF[:n],minlength=m.NBINS),p,out=np.zeros(m.NBINS),where=p>0)
        x0,y0=1384,752;ww,hh=445,345;ymax=max(float(m.EXP.max()),float(m.VP[0]+m.VP[1]),.01)*1.2
        def pxy(x,y):return (x0+ww*x/(m.NBINS*m.BIN_WIDTH),y0-hh*y/ymax)
        for y in np.linspace(0,ymax,5):
            q=pxy(0,y);c.line([q,pxy(m.NBINS*m.BIN_WIDTH,y)],DIM);c.text(x0-8,q[1],f"{y:.2f}",15,MUTED,anchor="rm")
        c.line([(x0,y0-hh),(x0,y0),(x0+ww,y0)],MUTED)
        for x in (0,30,60,90,120):c.text(pxy(x,0)[0],y0+12,x,17,MUTED,anchor="ma")
        for x,y,n0 in zip(lag,ex,p):
            if n0>=8:c.dot(pxy(x,min(y,ymax)),6,GOLD)
        if t>.72:
            h=np.linspace(0,120,120)[:int(ease((t-.72)/.28)*120)]
            c.line([pxy(x,y) for x,y in zip(h,m.gamma(h,m.VP))],CYAN,3)
        c.note(814,f"Nugget {m.VP[0]:.4f}");c.note(854,f"Partial sill {m.VP[1]:.4f}");c.note(894,f"Range {m.VP[2]:.1f} m");c.bar(n/len(m.PA))
        c.footer("Experimental pair semivariance → fitted spherical variogram")
    elif k==11:krige2(c,t)
    elif k==12:
        v=cam(c,12,t,m.BC.mean(0),3.0);v.mesh(a=30);v.blocks(m.BC,m.BGR)
        if t<.43:v.dots(m.EP,[gc(g) for g in m.EG],4,int(220*(1-ease(t/.43))))
        c.metric(200,"Drillholes",f"{len(m.HOLES):,}");c.metric(310,"Surface triangles",f"{len(m.TRI):,}");c.metric(420,"Estimated blocks",f"{len(m.BC):,}");c.metric(530,"Mean estimated Au",f"{m.BGR.mean():.3f}","g/t")
        c.note(677,"Spheroidal RBF / marching cubes",WHITE);c.note(723,"5 m composites / spherical variogram",WHITE);c.note(769,"Ordinary block kriging",WHITE);c.note(820,"Synthetic demonstration, not a resource estimate",GOLD,20);c.grade()
        c.footer("Four tables → 3D geological domain → estimated block model")
    elif k==13:swath2(c,t)
    elif k==14:pit2(c,t)
    elif k==15:mining2(c,t)
    return c.finish()
def main():
    global S,FPS
    ap=argparse.ArgumentParser();ap.add_argument("--chapter",type=int,required=True);ap.add_argument("--out",required=True);ap.add_argument("--preview",action="store_true");ap.add_argument("--stills",action="store_true");a=ap.parse_args()
    k=a.chapter-1;assert 0<=k<len(CHAPTERS);out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    if a.preview:S=1;FPS=30
    if a.stills:
        for i,t in enumerate((0,.10,.20,.35,.50,.65,.80,.95,1.0)):frame(k,t).save(out.with_name(out.stem+f"-{i}.jpg"),quality=92)
        return
    n=CHAPTERS[k][1]*FPS
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W*S}x{H*S}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-threads","4","-movflags","+faststart",str(out)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(n):
            p.stdin.write(frame(k,i/max(1,n-1)).tobytes())
            if i%(FPS*5)==0:print(f"Chapter {k+1:02d}: {i}/{n}",flush=True)
    finally:p.stdin.close()
    if p.wait()!=0:raise RuntimeError("Encode failed")
if __name__=="__main__":main()
