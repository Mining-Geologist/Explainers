"""Native 4K60 silent geoscience visualization; all geometry and values from model.py."""
import argparse,subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import model as m
W,H=1920,1080
S=2;FPS=60
CHAPTERS=[("Raw drillhole database",24),("Minimum curvature desurvey",50),("Lithology intervals",30),("Intrusion contacts",28),("Spheroidal RBF",58),("Marching cubes",52),("Assay domain clipping",30),("Length-weighted compositing",44),("Block discretization",32),("Experimental variogram",50),("Ordinary block kriging",62),("Estimated block model",34)]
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
    return ImageFont.truetype(str(p),round(n*S))
def xy(p):return tuple(round(float(v)*S) for v in p[:2])
class Canvas:
    def __init__(self,k,t):
        self.im=Image.new("RGB",(W*S,H*S),BG);self.d=ImageDraw.Draw(self.im,"RGBA")
        self.text(48,29,"MINING GEOLOGIST",25,CYAN,True)
        self.text(1872,34,"SYNTHETIC MODEL  /  SI UNITS",20,MUTED,anchor="ra")
        self.text(48,76,CHAPTERS[k][0],48,WHITE,True,maxw=1450)
        self.text(1872,88,f"{k+1:02d} / 12",32,GOLD,True,anchor="ra")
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
    def footer(self,s):self.text(48,1008,s,25,WHITE,True,maxw=1770)
    def bar(self,t,y=938):
        self.rect((1340,y,1850,y+9),DIM,r=4);self.rect((1340,y,1340+max(1,510*clip(t)),y+9),CYAN,r=4)
    def grade(self):
        self.note(902,"Au (g/t)",WHITE,20)
        for i in range(90):self.rect((1340+i*510/90,931,1340+(i+1)*510/90,944),gc(m.GRADE_MAX*i/89))
        self.text(1340,950,"0.0",18,MUTED);self.text(1850,950,f"{m.GRADE_MAX:.2f}+",18,MUTED,anchor="ra")
class View:
    def __init__(self,c,a=.62,e=.35,center=(0,0,-105),scale=2.2,cx=650,cy=566):
        self.c=c;self.center=np.array(center);self.scale=scale;self.cx=cx;self.cy=cy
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
    c=Canvas(k,t);v=View(c,.62+.24*np.sin((sum(d for _,d in CHAPTERS[:k])+t*CHAPTERS[k][1])*.019))
    if k==0:data(c,t);return c.im
    if k==1:
        h=m.H;d=240*ease(t/.67);j=min(4,max(0,np.searchsorted(m.MD,d,side="right")-1))
        if t<.67:
            v=View(c,.55+.3*t,.17,h.trace.mean(0),2.87)
            v.path(h.trace,DIM,2,100);v.path(h.at(np.linspace(0,d,max(2,int(d)+1))),CYAN,5)
            used=m.MD<=d;v.dots(h.xyz[used],[GOLD]*sum(used),6);v.dots([h.at(d)],[WHITE],8)
            for i,q in enumerate(v.p(h.xyz)):
                if used[i]:c.text(q[0]+16,q[1]-10,f"{m.MD[i]:.0f} m",20,GOLD,True)
            for i in (j,j+1):v.path([h.xyz[i],h.xyz[i]+22*h.u[i]],GOLD,2)
        else:
            v.grid();n=max(1,int(ease((t-.67)/.33)*len(m.HOLES)))
            for h0 in m.HOLES[:n]:v.path(h0.trace,CYAN,3);v.dots(h0.xyz,[GOLD]*len(h0.xyz),3)
        c.note(200,m.H.name+" / current survey interval",CYAN);c.eq(247,"β = acos(u₁ · u₂)");c.eq(291,"RF = 2 tan(β/2) / β");c.eq(335,"Δr = ΔMD · RF · (u₁ + u₂) / 2")
        c.note(405,f"MD {m.MD[j]:.0f} → {m.MD[j+1]:.0f} m")
        c.note(449,f"Azimuth {h.az[j]:.2f}° → {h.az[j+1]:.2f}°")
        c.note(493,f"Dip {h.dip[j]:.2f}° → {h.dip[j+1]:.2f}°")
        c.metric(541,"Dogleg angle",f"{np.rad2deg(h.beta[j]):.4f}","deg");c.metric(650,"Ratio factor",f"{h.rf[j]:.6f}")
        for i,l in enumerate("XYZ"):c.note(780+i*40,f"{l} = {h.at(d)[i]:+.3f} m",WHITE)
        c.bar(d/240);c.footer("Survey angles and depths → exact minimum-curvature trajectory")
    elif k==2:
        v.grid();holes(v);n=int(ease(t/.72)*len(GEO))
        if t<.72:intervals(v,GEO[:n],True,w=10)
        else:
            intervals(v,[r for r in GEO if r[3]!="Intrusion"],True,a=int(255-215*ease((t-.72)/.28)),w=9)
            intervals(v,[r for r in GEO if r[3]=="Intrusion"],True,w=12)
        c.metric(200,"Lithology intervals",f"{n} / {len(GEO)}")
        c.note(338,"Lithology filter",WHITE,29)
        for i,l in enumerate(m.LITH):
            y=409+i*105;c.rect((1340,y,1372,y+32),LC[l]);c.text(1390,y,l,29,WHITE if t<.72 or l=="Intrusion" else DIM,True)
            c.text(1850,y,sum(r[3]==l for r in GEO),26,MUTED,anchor="ra")
        c.metric(752,"Selected domain","Intrusion");c.bar(t);c.footer("Lithology intervals along desurveyed traces")
    elif k==3:
        v.grid();holes(v,75);intervals(v,[r for r in GEO if r[3]=="Intrusion"],True,a=125,w=12)
        n=int(ease(t/.45)*len(m.CONTACT));q=int(ease((t-.40)/.60)*len(m.P))
        if n:v.dots([r[2] for r in m.CONTACT[:n]],[WHITE]*n,7)
        v.dots(m.P[:q],[fc(z) for z in m.D[:q]],4,180)
        c.metric(200,"Contacts",f"{n} / {len(m.CONTACT)}");c.metric(310,"Constraints",f"{q} / {len(m.P)}")
        for j,(co,s) in enumerate([(WHITE,"0   contact"),(GOLD,"+   intrusion"),(BLUE,"−   host / exterior")]):
            yy=480+j*80;c.dot((1352,yy+13),9,co);c.text(1375,yy,s,30,co,True)
        c.note(777,"Negative exterior anchors constrain closure");c.note(825,"Synthetic boundary assumption",GOLD);c.bar(t)
        c.footer("Contact locations and signed constraints from logged intervals")
    elif k==4:
        v.grid();v.dots(m.P,[fc(d) for d in m.D],4,150)
        c.eq(200,"Sₘ(x) = 1 − λₘx   (x ≤ x*)");c.eq(244,"Sₘ(x) = (1+x²)⁻ᵐ/² / cₘ   (x > x*)");c.eq(288,"x = κₘr/R    •    f = −1 + ΣwᵢSₘ")
        c.note(340,f"m = {m.SPH_ORDER}   R = {m.L:.0f} m   λ = {m.SMOOTH:.0e}")
        if t<.33:
            p=ease(t/.33);a=np.clip(m.K,0,1);rgb=np.array([19,33,44])[None,None,:]*(1-a[:,:,None])+np.array(CYAN)[None,None,:]*a[:,:,None]
            rgb[int(np.ceil(len(a)*p)):]=np.array(BG)
            c.im.paste(Image.fromarray(rgb.astype(np.uint8)).resize((410*S,410*S),Image.Resampling.NEAREST),xy((1390,405)))
            c.note(838,f"Rows {int(len(a)*p)} / {len(a)}");c.eq(881,"(K + λI)w = d + 1");c.bar(p)
        elif t<.68:
            n=int(ease((t-.33)/.35)*len(m.P));i=max(0,n-1);q=v.p(m.Q);p=v.p(m.P)
            for j in range(max(0,n-18),n):c.line([p[j],q],GOLD if m.TERMS[j]>0 else BLUE,1.5,135)
            if n:c.line([p[i],q],WHITE,3)
            c.dot(q,10,CYAN);c.metric(414,"Running weighted sum",f"{m.PARTIAL[n]:+.6f}")
            c.note(530,f"Term {n} / {len(m.P)}",CYAN)
            c.eq(585,f"wᵢ = {m.W[i]:+.6f}");c.eq(635,f"Sₘ = {m.kernel(m.Q,m.P[i],m.L).item():.6f}");c.eq(685,f"wᵢSₘ = {m.TERMS[i]:+.6f}")
            c.note(803,f"Maximum fit residual {m.RES:.2e}");c.bar(n/len(m.P))
        else:
            i=min(m.F.shape[0]-1,int(ease((t-.68)/.32)*(m.F.shape[0]-1)));q=v.p(m.GRID[i]);f=m.F[i]
            for j,l in np.ndindex(f.shape[0]-1,f.shape[1]-1):
                c.poly([q[j,l],q[j+1,l],q[j+1,l+1],q[j,l+1]],fc(f[j:j+2,l:l+2].mean()),185)
            c.metric(414,"Field nodes",f"{m.F.size:,}");c.metric(530,"Slice easting",f"{m.AXES[0][i]:+.1f}","m")
            c.note(680,"Zero isosurface defines the intrusion",WHITE)
            for j,(co,s) in enumerate([(BLUE,"Negative"),(WHITE,"Zero"),(GOLD,"Positive")]):
                c.dot((1352,758+j*54),8,co);c.text(1375,745+j*54,s,24,co)
        c.footer("Order-3 spheroidal covariance kernel  /  live numerical evaluation")
    elif k==5:
        v.grid()
        if t<.18:n=int(ease(t/.18)*m.FIRST)
        elif t<.32:n=m.FIRST+int(ease((t-.18)/.14)*5)
        else:n=int(m.FIRST+5+ease((t-.32)/.68)*(m.NCELLS-m.FIRST-5))
        v.mesh(n,wire=True)
        c.metric(200,"Cells visited",f"{n:,} / {m.NCELLS:,}");c.metric(308,"Triangles emitted",f"{m.PREFIX[n]:,} / {len(m.TRI):,}")
        c.eq(438,"t = (0 − fₐ) / (fᵦ − fₐ)");c.eq(481,"v = a + t(b − a)")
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
    elif k==6:
        v.grid();v.mesh(a=int(220-165*ease(t/.32)))
        intervals(v,ASSAY[:int(ease((t-.13)/.42)*len(ASSAY))],a=int(210-170*ease((t-.60)/.4)),w=6)
        n=int(ease((t-.60)/.40)*len(CLIP));intervals(v,CLIP[:n],w=8)
        c.metric(200,"Original assays",f"{len(ASSAY):,}");c.metric(310,"Clipped intervals",f"{n:,} / {len(CLIP):,}")
        c.note(447,"Intersect 1 m curved-path segments with mesh");c.note(493,"Split intervals at entry / exit")
        c.metric(580,"Total length inside intrusion",f"{sum(b-a for _,a,b in m.RUNS):,.1f}","m");c.grade()
        c.footer("Transparent solid → assays inside the selected domain")
    elif k==7:
        v.grid();v.mesh(a=45);intervals(v,CLIP,a=75,w=5)
        if t<.62:
            rows=[r for r in COMP if r[0]==m.DEMO_I and r[1]>=m.DEMO_LO-1e-5 and r[2]<=m.DEMO_HI+1e-5]
            i,a,b,g,p,path=rows[min(len(rows)-1,int(ease(t/.62)*len(rows)))]
            v.path(path,GOLD,13,tube=True);v.dots([p],[gc(g)],9)
            raw=[r for r in m.CLIPPED if r[0]==i and r[2]>a and r[1]<b]
            c.note(200,m.NAMES[i]+f" / {a:.2f}–{b:.2f} m",CYAN);c.eq(255,"Zc = Σ(Lᵢ Zᵢ) / ΣLᵢ")
            c.note(345,"Overlapping assay segments",WHITE)
            x=1340
            for j,(_,l,h,z) in enumerate(raw):
                length=max(0,min(h,b)-max(l,a));width=510*length/(b-a)
                if j<9:c.text(1340,398+j*37,f"{length:.2f} m × {z:.3f} g/t",23,WHITE,mono=True)
                c.rect((x,869,x+width,895),gc(z));x+=width
            c.metric(751,"Composite grade",f"{g:.3f}","g/t");c.note(917,f"Support length {b-a:.3f} m")
        else:
            n=int(ease((t-.62)/.38)*len(COMP));intervals(v,COMP[:n],a=100,w=7);v.dots(m.CP[:n],[gc(g) for g in m.CG[:n]],6)
            c.metric(200,"Composites",f"{n} / {len(COMP)}");c.metric(310,"Full 5 m composites",str(m.GOOD.sum()));c.metric(420,"Residual intervals",str((~m.GOOD).sum()))
            c.eq(566,"Zc = Σ(Lᵢ Zᵢ) / ΣLᵢ");c.note(640,"Residuals retained; full supports estimated");c.grade()
        c.footer("Length-weighted 5 m compositing  /  midpoint grades")
    elif k==8:
        v.grid();v.mesh(a=40)
        if t<.42:v.blocks(m.CAND[:int(ease(t/.42)*len(m.CAND))],a=60,wire=True)
        else:v.blocks(m.BC[:int(ease((t-.42)/.58)*len(m.BC))],a=210)
        c.metric(200,"Parent block dimensions",f"{m.BS:.0f} × {m.BS:.0f} × {m.BS:.0f}","m");c.metric(310,"Candidate blocks",f"{len(m.CAND):,}");c.metric(420,"Selected blocks",f"{len(m.BC):,}")
        c.note(580,"Centroid inside extracted mesh");c.note(630,"Full parent-block support");c.note(680,"No subblocking or partial-volume correction",GOLD);c.note(756,"8 discretization points per block");c.bar(t)
        c.footer("Discretize the intrusion into parent blocks")
    elif k==9:
        v.grid();v.mesh(a=25);v.dots(m.EP,[gc(g) for g in m.EG],5,220)
        n=int(ease(t/.72)*len(m.PA));j=min(len(m.PA)-1,max(0,n-1))
        if n:
            a,b=m.PA[j],m.PB[j];v.path([m.EP[a],m.EP[b]],GOLD,3);v.dots([m.EP[a],m.EP[b]],[WHITE,GOLD],9)
        c.eq(200,"γ(h) = Σ[Z(x) − Z(x+h)]² / 2N(h)");c.note(253,"Omnidirectional  /  12 m lag bins");c.note(296,f"Pairs: {n:,} / {len(m.PA):,}");c.note(336,f"h = {m.DIST[j]:.2f} m    Δ²/2 = {m.DIFF[j]:.4f}")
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
    elif k==10:
        v.grid();v.mesh(a=25);ix,A,b,sol=m.SYSTEMS[m.TARGET];center=m.BC[m.TARGET];w=sol[:-1]
        if t<.65:
            v.blocks(m.BC,a=45);v.box(center-m.BS/2,center+m.BS/2,GOLD,3,255);v.dots(center+m.OFF,[WHITE]*len(m.OFF),4);v.dots(m.EP,[gc(g) for g in m.EG],4,100)
            n=int(ease(t/.30)*len(ix))
            for j in range(n):v.path([m.EP[ix[j]],center],CYAN if w[j]>=0 else BLUE,2,200);v.dots([m.EP[ix[j]]],[gc(m.EG[ix[j]])],7)
            c.eq(200,"[ Γ   1 ][ w ] = [ γ̄ᵥ ]");c.eq(243,"[ 1ᵀ  0 ][ μ ]   [  1  ]");c.note(291,"Mean semivariance to 8 block support nodes")
            c.note(333,f"Selected composites: {n} / {len(ix)}")
            if t<.34:
                a=A/max(np.max(np.abs(A)),1e-9);s=min(30,390/len(A));nr=int(ease(t/.34)*len(A))
                for i,j in np.ndindex(A.shape):
                    if i<nr:c.rect((1390+j*s,385+i*s,1390+(j+1)*s-1,385+(i+1)*s-1),np.array(CYAN)*(.15+.85*a[i,j]))
            else:
                for i in range(int(ease((t-.34)/.31)*len(ix))):
                    y=386+i*37;c.text(1340,y,f"{i+1:02d}  {w[i]:+.5f}",20,WHITE,mono=True)
                    c.rect((1608,y+3,1608+max(1,min(228,abs(w[i])*310)),y+22),CYAN if w[i]>=0 else BLUE)
                c.note(843,f"Σw = {w.sum():.6f}",CYAN);c.note(884,f"Z* = {m.BGR[m.TARGET]:.4f} g/t");c.note(927,f"Kriging variance = {m.BVAR[m.TARGET]:.5f}")
        else:
            n=int(ease((t-.65)/.35)*len(m.BC));v.blocks(m.BC[:n],m.BGR[:n])
            if n<len(m.BC):v.box(m.BC[n]-m.BS/2,m.BC[n]+m.BS/2,GOLD,3,255)
            c.metric(200,"Estimated blocks",f"{n:,} / {len(m.BC):,}");c.eq(330,"Z* = Σwᵢ Zᵢ");c.eq(376,"σ²K = wᵀγ̄ᵥ + μ − γ̄ᵥᵥ");c.metric(462,"Mean estimated grade",f"{m.BGR[:n].mean():.3f}" if n else "—","g/t")
            c.note(615,"12 nearest samples; maximum 3 per hole");c.note(665,"2 × 2 × 2 block discretization");c.bar(n/len(m.BC),760);c.grade()
        c.footer("Ordinary block kriging  /  calculated weights and live block estimates")
    else:
        v=View(c,.62+2.1*t,.38,m.BC.mean(0),3.0);v.mesh(a=30);v.blocks(m.BC,m.BGR)
        if t<.43:v.dots(m.EP,[gc(g) for g in m.EG],4,int(220*(1-ease(t/.43))))
        c.metric(200,"Drillholes",f"{len(m.HOLES):,}");c.metric(310,"Surface triangles",f"{len(m.TRI):,}");c.metric(420,"Estimated blocks",f"{len(m.BC):,}");c.metric(530,"Mean estimated Au",f"{m.BGR.mean():.3f}","g/t")
        c.note(677,"Spheroidal RBF / marching cubes",WHITE);c.note(723,"5 m composites / spherical variogram",WHITE);c.note(769,"Ordinary block kriging",WHITE);c.note(820,"Synthetic demonstration, not a resource estimate",GOLD,20);c.grade()
        c.footer("Four tables → 3D geological domain → estimated block model")
    return c.im
def main():
    global S,FPS
    ap=argparse.ArgumentParser();ap.add_argument("--chapter",type=int,required=True);ap.add_argument("--out",required=True);ap.add_argument("--preview",action="store_true");ap.add_argument("--stills",action="store_true");a=ap.parse_args()
    k=a.chapter-1;assert 0<=k<len(CHAPTERS);out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    if a.preview:S=1;FPS=30
    if a.stills:
        for i,t in enumerate((0,.25,.5,.75,.999)):frame(k,t).save(out.with_name(out.stem+f"-{i}.jpg"),quality=92)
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
