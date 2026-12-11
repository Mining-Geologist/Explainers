"""Original widescreen visual derivation and numerical fluid experiments."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from manim import *
from explainer.components import ExplainerScene,text
from explainer import style as S
from videos.sph_fluid_masterclass.model import *
from videos.sph_fluid_masterclass.narration import NARRATION
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from contextlib import contextmanager
config.frame_height=8;config.frame_width=128/9
BG=(14,17,23);WHITE=np.array([230,242,248]);BLUE=np.array([45,117,226]);TEAL=np.array([64,224,210]);GOLD=np.array([255,197,73]);RED=np.array([245,91,98]);DIM=np.array([102,133,158])
PAL=np.array([[20,49,104],[37,119,221],[57,224,211],[250,213,81],[248,98,67]],float)
LX=-3.43;RX=3.42
def rgba(c):return tuple(int(x) for x in np.clip(c,0,255))+(255,)
@lru_cache(None)
def font(n):
    p=Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf")
    if not p.exists():p=Path(str(p).replace("liberation2","liberation"))
    return ImageFont.truetype(str(p),n)
def ink(d,x,y,s,n=31,c=WHITE,anchor="lm"):d.text((x,y),str(s),font=font(n),fill=rgba(c),anchor=anchor)
def line(d,a,b,c=DIM,w=3):d.line([tuple(a[:2]),tuple(b[:2])],fill=rgba(c),width=w)
def dot(d,p,c,r=5,shine=False):
    x,y=p[:2];d.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c))
    if shine:d.ellipse((x-r*.55,y-r*.6,x,y-r*.04),fill=rgba(np.asarray(c)*.55+WHITE*.45))
def arrow(d,a,b,c=GOLD,w=4):
    a=np.array(a[:2]);b=np.array(b[:2]);v=b-a;l=np.linalg.norm(v)
    if l<2:return
    u=v/l;n=np.array([-u[1],u[0]]);line(d,a,b,c,w)
    d.polygon([tuple(b),tuple(b-14*u+6*n),tuple(b-14*u-6*n)],fill=rgba(c))
def colors(v,mode):
    q=np.clip((v-850)/300 if mode=="density" else v/60000 if mode=="pressure" else v/4,0,1)*(len(PAL)-1)
    i=np.minimum(q.astype(int),len(PAL)-2);f=q-i
    return PAL[i]*(1-f[:,None])+PAL[i+1]*f[:,None]
def scalar(f,key,mode):
    n=CFG[key][0];return f[:,2*n] if mode=="density" else f[:,2*n+1] if mode=="pressure" else np.linalg.norm(f[:,n:2*n],axis=1)
def blank(w=1000,h=800):return Image.new("RGBA",(w,h),BG+(255,))
def legend(d,x,y,w,mode,n=24):
    bounds={"density":(850,1150),"pressure":(0,60000),"speed":(0,4)}[mode]
    for i,c in enumerate(colors(np.linspace(*bounds,100),mode)):
        d.rectangle((x+int(i*w/100),y,x+int((i+1)*w/100),y+15),fill=rgba(c))
    lo,hi={"speed":("0","4+ m/s"),"density":("850","1150 kg/m3"),"pressure":("0","60+ kPa")}[mode]
    ink(d,x,y+40,lo,n,DIM);ink(d,x+w,y+40,hi,n,DIM,"rm")
def tank_draw(d,t,key="base",mode="speed",rect=(25,55,975,715),track=False,arrows=False):
    f=sample(t,key);p=f[:,:2];v=f[:,2:4];box=CFG[key][7];x0,y0,x1,y1=rect
    sc=min((x1-x0)/box[0],(y1-y0)/box[1]);left=(x0+x1-sc*box[0])/2;bottom=(y0+y1+sc*box[1])/2
    def pr(p):return np.asarray(p)*[sc,-sc]+[left,bottom]
    for x in np.linspace(0,box[0],15):line(d,pr([x,0]),pr([x,box[1]]),(25,39,52),1)
    for y in np.linspace(0,box[1],11):line(d,pr([0,y]),pr([box[0],y]),(25,39,52),1)
    q=pr(p);c=colors(scalar(f,key,mode),mode);rad=max(1.9,sc*CFG[key][1]*.43)
    for k in np.argsort(p[:,1]):dot(d,q[k],c[k],rad,rad>4)
    for a,b in [([0,box[1]],[0,0]),([0,0],[box[0],0]),([box[0],0],box)]:line(d,pr(a),pr(b),WHITE,3)
    if arrows:
        for i in range(0,len(p),13):arrow(d,q[i],q[i]+v[i]*[sc*.055,-sc*.055],TEAL,2)
    if track:
        i=demo()["i"];dot(d,q[i],GOLD,9,True);arrow(d,q[i],q[i]+v[i]*[sc*.12,-sc*.12],GOLD,4)
def tank(t=0.,key="base",mode="speed",track=False,arrows=False):
    im=blank();d=ImageDraw.Draw(im);tank_draw(d,t,key,mode,(40,75,960,665),track,arrows)
    ink(d,35,30,f"t = {t:5.2f} s",34);ink(d,965,30,f"{len(setup(key)[0]):,} particles",30,TEAL,"rm")
    ink(d,500,686,mode.upper(),25,WHITE,"mm");legend(d,230,710,540,mode);return np.array(im)
def three(t=0.,mode="speed",angle=.65):
    f=sample(t,"3d");p=f[:,:3];c=colors(scalar(f,"3d",mode),mode);im=blank(1100,800);d=ImageDraw.Draw(im)
    box=np.array(CFG["3d"][7]);center=box/2
    def pr(p):
        x,y,z=(np.asarray(p)-center).T;ca,sa=np.cos(angle),np.sin(angle);u=x*ca-y*sa;v=x*sa+y*ca;el=.48
        return np.stack([550+228*u,410-228*(z*np.cos(el)-v*np.sin(el)),v*np.cos(el)+z*np.sin(el)],-1)
    corners=np.array([(x,y,z) for x in (0,box[0]) for y in (0,box[1]) for z in (0,box[2])]);q=pr(corners)
    edges=[(i,j) for i in range(8) for j in range(i+1,8) if np.count_nonzero(corners[i]!=corners[j])==1]
    for i,j in edges:line(d,q[i],q[j],DIM,2)
    pp=pr(p)
    for i in np.argsort(pp[:,2]):dot(d,pp[i],c[i],4.8,True)
    for i,j in edges:
        if corners[i,2]==corners[j,2]==0:line(d,q[i],q[j],WHITE,3)
    ink(d,40,45,f"3D | {len(p):,} particles",33);ink(d,1060,45,f"t = {t:.2f} s",33,TEAL,"rm")
    ink(d,550,685,mode.upper(),26,WHITE,"mm");legend(d,285,718,530,mode);return np.array(im)
def kernel_view(H=.10,der=False):
    im=blank();d=ImageDraw.Draw(im);cx,cy=250,380;rr=220*H/.14
    for r in range(int(rr),0,-1):
        q=r/rr;val=(1-q)**4*(1+4*q);c=np.array([18,34,52])*(1-val)+TEAL*val
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=rgba(c))
    d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=rgba(GOLD),width=3);dot(d,(cx,cy),WHITE,8);arrow(d,(cx,cy),(cx+rr,cy),GOLD,4)
    ink(d,cx+rr/2,cy-30,"H",30,GOLD,"mm")
    x0,y0,x1,y1=525,635,950,125;line(d,(x0,y0),(x1,y0),WHITE,2);line(d,(x0,y0),(x0,y1),WHITE,2)
    r=np.linspace(0,.17,240);v=kernel(r,H,derivative=der);scale=max(abs(kernel(np.linspace(0,.06,120),.06,derivative=der)).max(),1)
    pts=np.c_[x0+(x1-x0)*r/.17,y0-np.abs(v)/scale*470]
    d.line([tuple(a) for a in pts],fill=rgba(RED if der else TEAL),width=5)
    hx=x0+(x1-x0)*H/.17;line(d,(hx,y0),(hx,y1),GOLD,2)
    ink(d,x0,y1-38,"|dW/dr|" if der else "W(r,H)",29);ink(d,x1,y0+35,"r (m)",25,DIM,"rm")
    ink(d,500,740,f"Support radius H = {H:.3f} m",34,GOLD,"mm");return np.array(im)
def local(fraction=1.,mode="density",H=.10):
    z=demo();f=z["f"];i=z["i"];p=f[:,:2];v=f[:,2:4];o=np.array([500.,360.]);sc=2450
    q=(p-p[i])*[sc,-sc]+o;im=blank();d=ImageDraw.Draw(im);r=H*sc
    d.ellipse((o[0]-r,o[1]-r,o[0]+r,o[1]+r),fill=(20,39,53,255),outline=rgba(TEAL),width=4)
    ids=z["ids"];terms=z["terms"];num=min(len(ids),int(fraction*len(ids)+1e-8))
    if mode=="radius":
        dist=np.linalg.norm(p-p[i],axis=1);ids=np.flatnonzero(dist<H);terms=z["m"]*kernel(dist[ids],H);num=len(ids)
    if mode=="vel":num=len(ids)
    for j in np.flatnonzero(np.linalg.norm(p-p[i],axis=1)<.155):
        if j not in ids:dot(d,q[j],DIM,6)
    for k,j in enumerate(ids):
        if i==j:continue
        c=BLUE*(1-min(1,terms[k]/max(terms)))+GOLD*min(1,terms[k]/max(terms))
        if mode!="vel":line(d,o,q[j],c if k<num else DIM,4 if k<num else 1)
        dot(d,q[j],c if k<num else DIM,10,True)
        if mode=="vel":arrow(d,q[j],q[j]+v[j]*[34,-34],BLUE,3)
    dot(d,o,GOLD,17,True)
    if mode=="vel":arrow(d,o,o+v[i]*[34,-34],GOLD,5)
    s=f"{len(ids)-1} neighbors | H = {H:.3f} m" if mode=="radius" else "Actual neighbor velocity vectors" if mode=="vel" else f"{num}/{len(ids)} terms | sum = {terms[:num].sum():.2f}"
    ink(d,500,740,s,32,TEAL,"mm");return np.array(im)
def density_table(fraction=0.):
    z=demo();ids=z["ids"];num=min(len(ids),int(fraction*len(ids)+1e-8));im=blank();d=ImageDraw.Draw(im)
    ink(d,45,42,"DENSITY SUM: ACTUAL TERMS",34,TEAL);ink(d,45,105,f"m = {z['m']:.5f} kg (unit depth)",29)
    ink(d,45,172,"j",25,DIM);ink(d,305,172,"r (m)",25,DIM);ink(d,670,172,"m W (kg/m3)",25,DIM)
    start=max(0,num-9)
    for k in range(start,num):
        y=220+(k-start)*48;d.rectangle((35,y-21,965,y+21),fill=(22,38,50,255) if k%2==0 else (16,30,42,255))
        ink(d,45,y,"self" if ids[k]==z["i"] else str(ids[k]),26,GOLD if k==0 else WHITE)
        ink(d,305,y,f"{z['d'][k]:.5f}",26);ink(d,950,y,f"{z['terms'][k]:.3f}",26,TEAL,"rm")
    line(d,(35,670),(965,670),DIM,2);ink(d,45,716,"Running total",31);ink(d,950,716,f"{z['terms'][:num].sum():.3f}",42,GOLD,"rm")
    return np.array(im)
def vectors(fraction=1.,kind="pressure"):
    z=demo();v=z["dp"] if kind=="pressure" else z["dv"] if kind=="viscosity" else np.vstack([z["dp"].sum(0),z["dv"].sum(0),[0,-G]])
    c=RED if kind=="pressure" else BLUE;pts=np.vstack([np.zeros(2),np.cumsum(v,axis=0)])
    mn=pts.min(0);mx=pts.max(0);sc=480/max(float((mx-mn).max()),1e-8);q=(pts-(mn+mx)/2)*[sc,-sc]+[500,350]
    im=blank();d=ImageDraw.Draw(im);num=min(len(v),int(fraction*len(v)+1e-8))
    for x in range(50,951,50):line(d,(x,75),(x,650),(24,39,51),1)
    for y in range(100,651,50):line(d,(50,y),(950,y),(24,39,51),1)
    for k in range(num):arrow(d,q[k],q[k+1],(RED,BLUE,GOLD)[k] if kind=="total" else c,4)
    arrow(d,q[0],q[num],TEAL,6);dot(d,q[0],WHITE,8);dot(d,q[num],GOLD,8)
    a=v[:num].sum(0);ink(d,40,34,"VECTOR SUM (m/s²)",35,TEAL);ink(d,40,700,f"Terms: {num}/{len(v)}",30)
    ink(d,960,700,f"({a[0]:+.3f}, {a[1]:+.3f})",34,GOLD,"rm");return np.array(im)
def step_panel(fraction=1.):
    z=demo();i=z["i"];v=z["f"][i,2:4];p=z["f"][i,:2];a=z["a"];vn=v+.001*a;pn=p+.001*vn
    rows=[("Position x",p),("Velocity v",v),("Acceleration a",a),("New velocity",vn),("New position",pn)]
    im=blank();d=ImageDraw.Draw(im);ink(d,40,42,"ONE ACTUAL STEP",39,TEAL);ink(d,40,112,"dt = 0.001 s",31,GOLD)
    for k,(s,val) in enumerate(rows):
        if k>=max(1,int(fraction*len(rows)+1e-7)):continue
        y=195+105*k;ink(d,40,y,s,30);ink(d,960,y,f"({val[0]:+.6f}, {val[1]:+.6f})",31,GOLD if k>2 else TEAL,"rm");line(d,(40,y+42),(960,y+42),DIM,1)
    return np.array(im)
def compare(t=0.,kind="viscosity"):
    im=blank(1800,900);d=ImageDraw.Draw(im);keys=["low","base","high"] if kind=="viscosity" else ["soft","stiff"]
    n=len(keys);w=1740/n;mode="speed" if kind=="viscosity" else "density"
    for i,k in enumerate(keys):
        x=30+i*w;cfg=CFG[k];name=f"nu = {cfg[4]:.3f} m²/s" if kind=="viscosity" else f"c = {cfg[3]:.0f} m/s"
        ink(d,x+w/2,46,name,35,[BLUE,TEAL,GOLD][i],"mm");tank_draw(d,t,k,mode,(x+12,85,x+w-12,515))
    legend(d,630,526,540,mode,23);series=[metrics(k) for k in keys];j=1 if kind=="viscosity" else 2
    x0,y0,x1,y1=170,655,1680,840;mx=max(float(s[j].max()) for s in series)*1.05+1e-9
    for k in range(5):
        y=y1-(y1-y0)*k/4;line(d,(x0,y),(x1,y),(39,56,72),1);ink(d,x0-6,y,f"{mx*k/4:.1f}" if j==1 else f"{100*mx*k/4:.1f}%",20,DIM,"rm")
    for k,s in enumerate(series):
        mask=s[0]<=t+.01;pts=np.c_[x0+(x1-x0)*s[0][mask]/4,y1-(y1-y0)*s[j][mask]/mx]
        if len(pts)>1:d.line([tuple(p) for p in pts],fill=rgba([BLUE,TEAL,GOLD][k]),width=4)
        if len(pts):dot(d,pts[-1],[BLUE,TEAL,GOLD][k],5)
    ink(d,x0,y0-25,"Kinetic energy (J)" if j==1 else "Peak positive density excess (%)",25)
    ink(d,x1,y1+26,"4 s",21,DIM,"rm");ink(d,1740,610,f"t = {t:.2f} s",34,GOLD,"rm");return np.array(im)
def tx(s,x=0,y=0,size=33,col=S.WHITE,w=5.8,bold=False):
    t=text(str(s),size,col,**({"weight":"BOLD"} if bold else {}))
    if t.width>w:t.scale_to_fit_width(w)
    return t.move_to([x,y,0])
def eq(s,x=LX,y=0,col=S.WHITE,w=6.05,h=.80):
    m=MathTex(s,color=col)
    if m.width>w:m.scale_to_fit_width(w)
    if m.height>h:m.scale_to_fit_height(h)
    return m.move_to([x,y,0])
def pic(fn,x=RX,w=6.25,**kw):
    m=ImageMobject(fn(**kw));m.scale_to_fit_width(w)
    if m.height>5.9:m.scale_to_fit_height(5.9)
    return m.move_to([x,-.04,0])
def swap(sc,img,fn,**kw):
    out=pic(fn,x=img.get_center()[0],w=img.width,**kw);sc.play(FadeIn(out),run_time=.32);sc.remove(img);return out
def animate(sc,img,fn,a,b,seconds):
    steps=max(1,int(seconds*18));last=[None]
    def upd(m,alpha):
        k=round(alpha*steps)
        if k==last[0]:return
        last[0]=k;m.pixel_array[:]=fn(a+(b-a)*k/steps)
    sc.play(UpdateFromAlphaFunc(img,upd),run_time=max(.25,seconds),rate_func=linear)
def dur(t,leave=.8,cap=30):return max(.5,min(cap,t.get_remaining_duration(-leave)))
class Chapter(ExplainerScene):
    def heading(self,num,s):
        self.h=tx(s,0,3.26,46,S.WHITE,12.5,True);self.tag=tx(f"FLUID SIMULATION / {num:02d}",-4.9,3.77,19,S.TEAL,3.9,True)
        self.add(self.h,self.tag);self.panel=[]
    def title(self,s):self.play(Transform(self.h,tx(s,0,3.26,46,S.WHITE,12.5,True)),run_time=.35)
    @contextmanager
    def beat(self,spoken,caption):
        cap=tx(caption,0,-3.48,26,S.WHITE,12.5,True);self.add(cap)
        with self.narrate(spoken) as t:yield t
        self.remove(cap)
    def formulas(self,*rows):
        if self.panel:self.play(*[FadeOut(m) for m in self.panel],run_time=.35)
        self.panel=list(rows)
        for m in rows:self.play(Write(m) if isinstance(m,MathTex) else FadeIn(m),run_time=.55)
    def audit(self):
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
                if min(r,cr)-max(l,cl)>.06 and min(t,ct)-max(b,cb)>.06:raise RuntimeError("OVERLAP: "+str(getattr(a,"text",getattr(a,"tex_string","")))+" / "+str(getattr(c,"text",getattr(c,"tex_string",""))))
    def play(self,*a,**kw):
        r=super().play(*a,**kw);self.audit();return r
class S1_Opening(Chapter):
    def construct(self):
        n=NARRATION["S1_Opening"];self.heading(1,"How can particles become water?");img=pic(three,x=0,w=8.1,t=.35)
        with self.beat(n[0],"Real 3D calculations | colors = particle speed") as t:
            self.add(img);animate(self,img,lambda q:three(q,angle=.56+.20*q),.35,3.6,dur(t))
        with self.beat(n[1],"From local equations to global fluid motion") as t:
            self.play(img.animate.scale_to_fit_width(6.2).move_to([RX,-.04,0]),run_time=.7)
            self.formulas(tx("Density",LX,1.65,40,S.TEAL,bold=True),tx("Pressure & viscosity",LX,.45,40,S.YELLOW,bold=True),tx("Time integration",LX,-.75,40,S.WHITE,bold=True),tx("Parameter experiments",LX,-1.95,34,S.GREY))
            img=swap(self,img,tank,t=0.);animate(self,img,lambda q:tank(q,arrows=True),0,4,dur(t))
        with self.beat(n[2],"Moving fluid parcels, not individual atoms") as t:
            self.formulas(eq(r"m_i,\quad\mathbf{x}_i,\quad\mathbf{v}_i",LX,1.3,S.YELLOW),tx("Fixed mass",LX,.2,32),tx("Moving position and velocity",LX,-.85,32,S.TEAL))
            animate(self,img,lambda q:tank(q,track=True),0,.45,dur(t))
class S2_Continuum(Chapter):
    def construct(self):
        n=NARRATION["S2_Continuum"];self.heading(2,"Start with the fluid equations");img=pic(tank,t=.1,mode="density");self.add(img)
        rows=[
          [eq(r"\frac{D\rho}{Dt}=-\rho\nabla\cdot\mathbf{v}",LX,1.05,S.TEAL),tx("Mass of each parcel is fixed",LX,-.2,34),eq(r"V_i=\frac{m_i}{\rho_i}",LX,-1.4,S.YELLOW)],
          [eq(r"\frac{D\mathbf{v}}{Dt}=-\frac{\nabla p}{\rho}+\nu\nabla^2\mathbf{v}+\mathbf{g}",LX,1.35,S.WHITE,h=.95),tx("Pressure gradient",LX,.1,36,S.YELLOW),tx("Viscous diffusion",LX,-.85,36,S.TEAL),tx("Gravity",LX,-1.8,36)],
          [eq(r"\frac{d\mathbf{x}_i}{dt}=\mathbf{v}_i",LX,1.15,S.TEAL),eq(r"\frac{d\mathbf{v}_i}{dt}=\mathbf{a}_i",LX,-.1,S.YELLOW),tx("Neighbor-based approximation",LX,-1.4,34,S.GREY)],
          [eq(r"p=p(\rho)",LX,1.15,S.YELLOW),tx("Allow density variations",LX,0,36),tx("Simplified educational model",LX,-1.3,32,S.GREY)]]
        for k,cap in enumerate(["Conservation of mass","Pressure, viscosity and gravity","Follow moving material","Weakly compressible approximation"]):
            with self.beat(n[k],cap) as t:
                self.formulas(*rows[k]);animate(self,img,lambda q:tank(q,mode=["density","speed","speed","pressure"][k],track=k==2,arrows=k==1),0,4,dur(t))
class S3_Kernel(Chapter):
    def construct(self):
        n=NARRATION["S3_Kernel"];self.heading(3,"A smooth field from discrete particles");img=pic(kernel_view,H=.10);self.add(img)
        rows=[
          [eq(r"r_{ij}=\|\mathbf{x}_i-\mathbf{x}_j\|",LX,1.2),eq(r"q=r_{ij}/H",LX,0,S.YELLOW),eq(r"W=0\quad(q\geq1)",LX,-1.2,S.TEAL)],
          [eq(r"W(r,H)=\alpha(1-q)^4(1+4q)",LX,1.2,S.TEAL),eq(r"0\leq q<1",LX,0),eq(r"W=0\quad q\geq1",LX,-1.2,S.YELLOW)],
          [eq(r"\int_{\mathbb R^2}W\,dA=1",LX,1.2),eq(r"\alpha_{2D}=\frac{7}{\pi H^2}",LX,0,S.TEAL),tx("Wider support, lower peak",LX,-1.35,34,S.YELLOW)],
          [eq(r"\frac{dW}{dr}=-\frac{20\alpha}{H}q(1-q)^3",LX,1.25,S.YELLOW),eq(r"\nabla_i W=\frac{dW}{dr}\frac{\mathbf{x}_i-\mathbf{x}_j}{r_{ij}}",LX,-.05,S.TEAL,h=.95),tx("Zero derivative at center and edge",LX,-1.55,31,S.GREY)],
          [eq(r"N(N-1)=1{,}438{,}800",LX,1.25),tx("Spatial search: cKDTree",LX,0,36,S.TEAL),tx("Rebuild as particles move",LX,-1.25,34,S.YELLOW)]]
        for k,cap in enumerate(["Distance controls the weight","Wendland C2 compact support","Normalize the kernel","Differentiate to obtain the gradient","Only nearby pairs interact"]):
            with self.beat(n[k],cap) as t:
                self.formulas(*rows[k])
                if k==4:
                    img=swap(self,img,local,mode="radius",H=.065);animate(self,img,lambda H:local(1.,mode="radius",H=H),.065,.135,dur(t))
                else:animate(self,img,lambda H:kernel_view(H,k==3),.06,.14,dur(t))
class S4_Density(Chapter):
    def construct(self):
        n=NARRATION["S4_Density"];self.heading(4,"Calculate an actual particle density");z=demo();img=pic(local,fraction=1.);self.add(img)
        with self.beat(n[0],"Freeze the simulation at t = 0.45 s") as t:self.formulas(tx(f"Particle {z['i']}",LX,1.2,44,S.YELLOW,bold=True),tx(f"{len(z['ids'])-1} neighbors + self",LX,0,40,S.TEAL),tx("Support radius = 0.10 m",LX,-1.3,34))
        with self.beat(n[1],"Multiply mass by the distance weight") as t:self.formulas(eq(r"\rho_i=\sum_j m_j W(r_{ij},H)",LX,1.2,S.TEAL),eq(r"m_j=\mathrm{constant}",LX,0),tx("Unit out-of-plane depth",LX,-1.4,32,S.GREY))
        with self.beat(n[2],"Actual distance, weight and running total") as t:
            self.formulas();left=pic(local,x=LX,fraction=0.);self.play(FadeIn(left),run_time=.3);img=swap(self,img,density_table,fraction=0.)
            seconds=dur(t);steps=max(1,int(seconds*18));last=[None]
            def upd(m,alpha):
                k=round(alpha*steps)
                if k==last[0]:return
                last[0]=k;f=k/steps;left.pixel_array[:]=local(f);img.pixel_array[:]=density_table(f)
            self.play(UpdateFromAlphaFunc(left,upd),run_time=seconds,rate_func=linear);self.play(FadeOut(left),run_time=.3)
        with self.beat(n[3],"Calibrate mass on the interior lattice") as t:
            self.formulas(eq(r"m=\frac{\rho_0}{\sum_j W(r_{ij},H)}",LX,1.25),tx(f"m = {z['m']:.5f} kg",LX,.05,40,S.YELLOW),tx("Free surfaces truncate support",LX,-1.35,34,S.GREY));img=swap(self,img,local,fraction=1.)
        with self.beat(n[4],"Color particles by estimated density") as t:
            self.formulas(tx("Blue: low density",LX,1.15,40,S.BLUE),tx("Warm: high density",LX,0,40,S.YELLOW),tx("Fixed common color scale",LX,-1.3,34,S.GREY));img=swap(self,img,tank,t=0.,mode="density");animate(self,img,lambda q:tank(q,mode="density"),0,4,dur(t))
class S5_Pressure(Chapter):
    def construct(self):
        n=NARRATION["S5_Pressure"];self.heading(5,"Convert density to pressure");z=demo();img=pic(local,fraction=1.);self.add(img)
        with self.beat(n[0],"Clipped linear equation of state") as t:self.formulas(eq(r"p_i=c^2\max(\rho_i-\rho_0,0)",LX,1.4,S.YELLOW),eq(r"\rho_0=1000\ \mathrm{kg/m^3}",LX,.15),tx("Negative pressure clipped",LX,-1.25,32,S.GREY))
        with self.beat(n[1],"Substitute the computed density") as t:self.formulas(eq(r"c=22\ \mathrm{m/s}",LX,1.5),tx(f"Density = {z['rho'][z['i']]:.3f} kg/m3",LX,.45,34,S.TEAL),tx(f"Pressure = {z['pressure'][z['i']]/1000:.3f} kPa",LX,-.7,39,S.YELLOW,bold=True),tx("Numerical sound speed",LX,-1.8,30,S.GREY))
        with self.beat(n[2],"Symmetric SPH pressure acceleration") as t:
            self.formulas(eq(r"\mathbf{a}_i^p=-\sum_jm_j\left(\frac{p_i}{\rho_i^2}+\frac{p_j}{\rho_j^2}\right)\nabla_i W",LX,1.1,h=1.05),tx("Pair pressure coefficient",LX,-.25,36,S.YELLOW),tx("Kernel gradient supplies direction",LX,-1.45,30,S.TEAL));img=swap(self,img,vectors,fraction=0.,kind="pressure");animate(self,img,lambda f:vectors(f,"pressure"),0,.55,dur(t))
        with self.beat(n[3],"Pair forces are equal and opposite") as t:
            self.formulas(eq(r"\nabla_j W_{ji}=-\nabla_i W_{ij}",LX,1.2,S.TEAL),eq(r"\mathbf{F}_{ij}=-\mathbf{F}_{ji}",LX,0,S.YELLOW),tx("Internal momentum conserved",LX,-1.3,34));animate(self,img,lambda f:vectors(f,"pressure"),.55,1,dur(t))
        with self.beat(n[4],"Pressure is one part of acceleration") as t:
            a=z["dp"].sum(0);self.formulas(tx("Pressure acceleration",LX,1.15,38,S.YELLOW),tx(f"({a[0]:+.4f}, {a[1]:+.4f}) m/s²",LX,0,38),tx("Next: viscosity and gravity",LX,-1.35,34,S.GREY));img=swap(self,img,tank,t=.45,mode="pressure",track=True);animate(self,img,lambda q:tank(q,mode="pressure",track=True),.45,4,dur(t))
class S6_Viscosity(Chapter):
    def construct(self):
        n=NARRATION["S6_Viscosity"];self.heading(6,"Viscosity smooths velocity differences");z=demo();img=pic(local,mode="vel");self.add(img)
        with self.beat(n[0],"Neighbors exchange momentum") as t:self.formulas(eq(r"\mathbf{v}_{ji}=\mathbf{v}_j-\mathbf{v}_i",LX,1.15,S.TEAL),eq(r"\mathbf{a}_{ij}^{\nu}=C_{ij}(\mathbf{v}_j-\mathbf{v}_i)",LX,-.1),tx("Opposite pair accelerations",LX,-1.5,31,S.GREY))
        with self.beat(n[1],"Positive pair weight damps relative motion") as t:self.formulas(eq(r"C_{ij}=\frac{2\nu m_j}{\bar\rho_{ij}}\frac{-r_{ij}W'(r_{ij})}{r_{ij}^2+0.01H^2}",LX,1.2,h=1.0),eq(r"\bar\rho_{ij}=(\rho_i+\rho_j)/2",LX,-.05,S.TEAL),eq(r"C_{ij}\geq0",LX,-1.4,S.YELLOW))
        with self.beat(n[2],"Compute the real viscous acceleration") as t:
            a=z["dv"].sum(0);self.formulas(eq(r"\mathbf{a}_i^\nu=\sum_j C_{ij}(\mathbf{v}_j-\mathbf{v}_i)",LX,1.2,S.TEAL),tx("nu = 0.09 m²/s",LX,0,35),tx(f"({a[0]:+.3f}, {a[1]:+.3f}) m/s²",LX,-1.25,38,S.YELLOW));img=swap(self,img,vectors,fraction=0.,kind="viscosity");animate(self,img,lambda f:vectors(f,"viscosity"),0,1,dur(t))
        with self.beat(n[3],"Add pressure, viscosity and gravity") as t:
            self.formulas(eq(r"\mathbf{g}=(0,-9.81)\ \mathrm{m/s^2}",LX,1.3,S.YELLOW),eq(r"\mathbf{a}_i=\mathbf{a}_i^p+\mathbf{a}_i^\nu+\mathbf{g}",LX,0),tx("Total acceleration",LX,-1.3,35,S.TEAL));img=swap(self,img,vectors,fraction=0.,kind="total");animate(self,img,lambda f:vectors(f,"total"),0,1,dur(t))
        with self.beat(n[4],"Internal forces cancel; viscosity dissipates relative motion") as t:
            self.formulas(eq(r"\sum_i m_i(\mathbf{a}_i-\mathbf{g})=\mathbf{0}",LX,1.15),eq(r"\dot E_{ij}^{\nu}=-m C_{ij}\|\mathbf{v}_i-\mathbf{v}_j\|^2\leq0",LX,-.05,S.TEAL),tx("Walls can exchange momentum",LX,-1.4,31,S.GREY));img=swap(self,img,tank,t=.45,arrows=True);animate(self,img,lambda q:tank(q,arrows=True),.45,4,dur(t))
class S7_Integrator(Chapter):
    def construct(self):
        n=NARRATION["S7_Integrator"];self.heading(7,"Advance the simulation in time");img=pic(step_panel,fraction=0.);self.add(img)
        with self.beat(n[0],"Semi-implicit Euler") as t:self.formulas(eq(r"\mathbf{v}_i^{n+1}=\mathbf{v}_i^n+\Delta t\,\mathbf{a}_i^n",LX,1.3,S.TEAL),eq(r"\mathbf{x}_i^{n+1}=\mathbf{x}_i^n+\Delta t\,\mathbf{v}_i^{n+1}",LX,0,S.YELLOW),eq(r"\Delta t=0.001\ \mathrm{s}",LX,-1.3))
        with self.beat(n[1],"Use the actual numerical values") as t:animate(self,img,step_panel,0,1,dur(t))
        with self.beat(n[2],"Simplified reflective wall conditions") as t:
            self.formulas(eq(r"x_k\leftarrow\operatorname{clip}(x_k,a_k,b_k)",LX,1.3),eq(r"v_{\perp}\leftarrow-0.25v_{\perp}",LX,0,S.YELLOW),tx("Only for outward wall crossings",LX,-1.35,32,S.GREY));img=swap(self,img,tank,t=.3);animate(self,img,lambda q:tank(q,arrows=True),.3,4,dur(t))
        with self.beat(n[3],"Repeat from the new configuration") as t:
            self.formulas(tx("Neighbors, density, pressure",LX,1.6,33,S.TEAL),tx("Pressure + viscosity + gravity",LX,.45,33,S.YELLOW),tx("Integrate velocity and position",LX,-.7,33),tx("Handle boundaries; repeat",LX,-1.85,33,S.GREY));animate(self,img,lambda q:tank(q,track=True),0,4,dur(t))
        with self.beat(n[4],"Time step is constrained by signal speed and other forces") as t:
            self.formulas(eq(r"\Delta t\lesssim C_{\rm CFL}\frac{H}{c+v_{\max}}",LX,1.2,S.TEAL),eq(r"\Delta t_{\nu}\propto\frac{H^2}{\nu}",LX,0,S.YELLOW),tx("Illustrative restrictions",LX,-1.4,29,S.GREY));animate(self,img,lambda q:tank(q),0,4,dur(t))
class S8_Experiments(Chapter):
    def construct(self):
        n=NARRATION["S8_Experiments"];self.heading(8,"Experiment: change just one parameter");img=pic(compare,x=0,w=12.45,t=0.);self.add(img)
        for k,cap in enumerate(["Identical initial states; different viscosities","Same speed scale, same physical time","Actual kinetic energy curves","Pressure stiffness: c = 14 versus 34 m/s","Stiffness changes numerical restrictions"]):
            with self.beat(n[k],cap) as t:
                if k==3:self.title("Experiment: pressure stiffness");img=swap(self,img,compare,t=0.,kind="stiffness")
                animate(self,img,lambda q:compare(q,"viscosity" if k<3 else "stiffness"),0,4,dur(t))
        with self.beat(n[5],"Change support on a frozen frame, not a new simulation") as t:
            self.play(FadeOut(img),run_time=.3);img=pic(local,mode="radius",H=.065);self.add(img)
            self.formulas(eq(r"q=r/H",LX,1.2,S.TEAL),tx("Larger H: more neighbors",LX,0,37,S.YELLOW),tx("Recalibrate mass and resolution",LX,-1.3,31,S.GREY));animate(self,img,lambda H:local(1.,mode="radius",H=H),.065,.135,dur(t))
class S9_Finale(Chapter):
    def construct(self):
        n=NARRATION["S9_Finale"];self.heading(9,"The same mathematics in three dimensions");img=pic(three,t=0.,angle=.5);self.add(img)
        with self.beat(n[0],"3,078 particles | genuine 3D neighbor search") as t:
            self.formulas(eq(r"\alpha_{3D}=\frac{21}{2\pi H^3}",LX,1.3,S.TEAL),eq(r"\mathbf{x}_i=(x_i,y_i,z_i)",LX,.05),tx("Same local pair-force equations",LX,-1.3,34,S.YELLOW));animate(self,img,lambda a:three(0.,angle=a),.4,1.2,dur(t))
        with self.beat(n[1],"Actual 3D flow, colored by speed") as t:
            self.formulas();self.play(img.animate.scale_to_fit_width(8.1).move_to([0,-.04,0]),run_time=.65);animate(self,img,lambda q:three(q,"speed",.55+.25*q),0,3.6,dur(t))
        with self.beat(n[2],"Same solution: speed, density, pressure") as t:
            animate(self,img,lambda q:three(q,"density",.8+.17*q),0,3.6,8);animate(self,img,lambda q:three(q,"pressure",1.5+.12*q),0,3.6,dur(t))
        with self.beat(n[3],"The full simulation loop") as t:
            self.play(img.animate.scale_to_fit_width(6.25).move_to([RX,-.04,0]),run_time=.55)
            self.formulas(tx("1. Find neighbors",LX,1.85,36,S.TEAL),tx("2. Sum density & pressure",LX,.65,36,S.YELLOW),tx("3. Sum accelerations",LX,-.55,36),tx("4. Integrate and repeat",LX,-1.75,36,S.GREY));animate(self,img,lambda q:three(q,"speed",.65+.18*q),0,3.6,dur(t))
        with self.beat(n[4],"Educational model, not validated engineering CFD") as t:
            self.formulas(tx("Simplified walls & pressure law",LX,1.3,33),tx("No surface tension or turbulence closure",LX,0,30,S.GREY),tx("Validate before engineering use",LX,-1.3,34,S.YELLOW));animate(self,img,lambda q:three(q,"density",1.25+.13*q),0,3.6,dur(t))
        with self.beat(n[5],"SPH: fluid motion emerges from local interactions") as t:
            self.title("Smoothed particle hydrodynamics");self.formulas(tx("FROM PARTICLES",LX,1.25,49,bold=True),tx("TO FLUIDS",LX,0,52,S.TEAL,bold=True),tx("Mass, density, forces, motion",LX,-1.35,30,S.GREY));animate(self,img,lambda q:three(q,"speed",.6+.30*q),0,3.6,dur(t))
