"""Original numerical FEM animation: mesh, element, assembly, solve and stress."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.finite_element_method_short.model import *
from videos.finite_element_method_short.narration import NARRATION
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
N=760;BG=(14,17,23,255)
WHITE=(230,241,246);TEAL=(69,212,194);GOLD=(250,191,75);BLUE=(66,145,227);MUTED=(101,126,147)
PAL=np.array([[27,60,125],[31,127,187],[58,190,181],[233,213,82],[246,127,54],[215,55,69]],float)
def rgba(c,a=255):return tuple(np.clip(c,0,255).astype(int))+(a,)
@lru_cache(None)
def font(n):
    p=Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf")
    if not p.exists():p=Path(str(p).replace("liberation2","liberation"))
    return ImageFont.truetype(str(p),n)
def txt(d,p,s,n=26,c=WHITE,anchor="mm"):
    d.text(tuple(p),str(s),font=font(n),fill=rgba(c),anchor=anchor)
def line(d,a,b,c,w=3):
    d.line([tuple(a),tuple(b)],fill=rgba(c),width=w)
def dot(d,p,c=WHITE,r=5):
    x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c))
def arrow(d,a,b,c=GOLD,w=4):
    a=np.array(a,float);b=np.array(b,float);v=b-a
    if np.linalg.norm(v)<1:return
    u=v/np.linalg.norm(v);n=np.array([-u[1],u[0]])
    line(d,a,b,c,w);d.polygon([tuple(b),tuple(b-17*u+7*n),tuple(b-17*u-7*n)],fill=rgba(c))
def stress_color(f):
    x=np.clip(f,0,1)*(len(PAL)-1);i=min(int(x),len(PAL)-2)
    return PAL[i]*(1-x+i)+PAL[i+1]*(x-i)
def beam(d,center=(360,120),scale=125,f=0.,count=None,stress=False,nodes=True,clamp=True,load=True):
    # Rotate the view by 90 degrees: the physical downward load points right on screen.
    def pr(p):return np.c_[center[0]-scale*p[:,1],center[1]+scale*p[:,0]]
    q=pr(P+f*EXAG*UE);base=pr(P)
    if count is None:count=len(T)
    # Thin ghost of the undeformed boundary.
    if f>0:
        corners=pr(np.array([[0,-H/2],[L,-H/2],[L,H/2],[0,H/2]]))
        for j in range(4):line(d,corners[j],corners[(j+1)%4],MUTED,2)
    if count==0:
        corners=pr(np.array([[0,-H/2],[L,-H/2],[L,H/2],[0,H/2]]))
        d.polygon([tuple(x) for x in corners],fill=(25,64,84,255),outline=rgba(TEAL))
    for i,tri in enumerate(T[:count]):
        c=stress_color(f*VM[i]/VM.max()) if stress else (24,73,88)
        d.polygon([tuple(p) for p in q[tri]],fill=rgba(c),outline=rgba((22,43,55) if stress else BLUE))
    if nodes and count:
        ids=np.unique(T[:count])
        for i in ids:dot(d,q[i],WHITE,2 if scale<100 else 3)
    if clamp:
        x,y=center
        line(d,(x-scale*H/2-20,y),(x+scale*H/2+20,y),WHITE,6)
        for j in np.linspace(x-scale*H/2-15,x+scale*H/2+15,10):
            line(d,(j,y),(j-10,y-15),MUTED,3)
    if load:
        p=q[TIP].mean(0)
        arrow(d,p+[7,0],p+[max(12,70*f) if stress else 70,0],GOLD,5)
    return q
def full(value=0.,mode="stress"):
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im)
    if mode=="mesh":
        count=int(np.clip(value,0,1)*len(T));beam(d,count=count,load=False)
        txt(d,(380,674),f"{count:,} / {len(T)} triangles",32,TEAL)
        txt(d,(380,718),f"{len(P)} nodes when complete",25,MUTED)
    elif mode=="boundary":
        beam(d,load=value>.5)
        if value>.5:txt(d,(540,638),"15 kN",30,GOLD)
        else:txt(d,(380,68),"Both components fixed",26,WHITE)
        txt(d,(380,710),"350 DOFs  |  336 free",28,TEAL)
    else:
        f=np.clip(value,0,1)
        beam(d,f=f,stress=True,nodes=False,center=(310,95),scale=122)
        txt(d,(380,45),"Deformation ×500",26,GOLD)
        txt(d,(380,625),f"Tip displacement: {TIP_MM*f:.3f} mm",30,WHITE)
        for i in range(200):
            x=100+int(i*560/200);x2=100+int((i+1)*560/200)
            d.rectangle((x,670,x2,690),fill=rgba(stress_color(i/199)))
        txt(d,(100,718),"0",23,MUTED);txt(d,(660,718),f"{MAX_MPA:.2f} MPa",23,MUTED)
    return np.asarray(im)
def element(value=0.,mode="shape"):
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im)
    ids=T[DEMO];p=P[ids];center=p.mean(0);q=(p-center)*[2150,-2150]+[360,288]
    # Remove rigid translation for a readable local strain illustration.
    # Exaggerate only the relative displacement within this actual element.
    du=UE[ids]-UE[ids].mean(0);delta=du*[2150,-2150]*18000
    # The geometric strain is exaggerated for visibility, not used in stress calculations.
    v=q+value*delta
    for j in range(3):line(d,q[j],q[(j+1)%3],MUTED,3)
    d.polygon([tuple(x) for x in v],fill=(25,75,88,255),outline=rgba(TEAL))
    for j in range(3):
        line(d,q[j],v[j],GOLD,4);dot(d,q[j],MUTED,6);dot(d,v[j],WHITE,9)
        # Keep identifiers compact.
        txt(d,v[j]+[0,-23],f"N{ids[j]}",23,WHITE)
    if mode=="shape":
        txt(d,(380,540),"Local shape change exaggerated",25,GOLD)
        for j,(s,e) in enumerate(zip(("εx","εy","γxy"),STRAIN[DEMO])):
            txt(d,(380,590+j*42),f"{s}: {e*value*1e6:+.1f} microstrain",26,TEAL)
    else:
        txt(d,(380,510),"Actual element stiffness (MN/m)",25,WHITE)
        a=KES[DEMO]/1e6
        for i,j in np.ndindex(a.shape):
            x=110+j*90;y=539+i*31
            if i==j:d.rectangle((x,y,x+87,y+29),fill=(23,68,73,255))
            txt(d,(x+44,y+15),f"{a[i,j]:.0f}",20,GOLD if i==j else WHITE)
    return np.asarray(im)
@lru_cache(maxsize=24)
def assembled(count):
    a=np.zeros((ND,ND))
    np.add.at(a,(ROW[:count].ravel(),COL[:count].ravel()),KES[:count].ravel())
    return a
def assembly(value=0.):
    count=min(len(T),int(value*len(T)))
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im)
    q=beam(d,center=(175,108),scale=115,count=count,load=False,nodes=False)
    if count<len(T):
        d.polygon([tuple(p) for p in q[T[count]]],fill=rgba(GOLD))
    a=assembled(count)
    # Actual signed nonzero contributions. The magnitudes use a log scale.
    strength=np.log1p(np.abs(a)/1e6)/np.log1p(np.abs(K.data).max()/1e6)
    rgb=np.zeros((ND,ND,3),float)+[18,29,42]
    positive=a>0;negative=a<0
    rgb[positive]=(np.array(TEAL)*strength[positive,None]+[18,29,42])
    rgb[negative]=(np.array(GOLD)*strength[negative,None]+[18,29,42])
    patch=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((385,385),Image.Resampling.NEAREST)
    im.paste(patch,(344,153))
    txt(d,(536,105),"Global stiffness K",27,WHITE)
    txt(d,(536,571),f"{ND} × {ND}",29,TEAL)
    txt(d,(380,666),f"Assembled {count} / {len(T)} elements",29,GOLD)
    txt(d,(380,711),"Shared node indices → shared entries",25,MUTED)
    return np.asarray(im)
def pic(fn,**kw):return ImageMobject(fn(**kw)).scale_to_fit_width(3.8).move_to([-.12,.27,0])
def swap(scene,img,fn,**kw):
    out=pic(fn,**kw);scene.play(FadeIn(out),run_time=.35);scene.remove(img);return out
def anim(scene,img,fn,a,b,seconds):
    last=[None]
    def update(m,alpha):
        v=a+(b-a)*alpha;k=round(v,4)
        if k==last[0]:return
        last[0]=k;m.pixel_array[:]=fn(v)
    scene.play(UpdateFromAlphaFunc(img,update),run_time=max(.5,seconds),rate_func=linear)
def dur(t,leave=.65,cap=20):return max(.5,min(cap,t.get_remaining_duration(-leave)))
class S1_Beam(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Beam"];h=title("How does a computer predict bending?");s=sub("A real elastic beam simulation")
        img=pic(full,value=0.)
        with self.beat(n[0],"Calculated displacements and stress") as t:
            self.add(h,s,img);anim(self,img,full,0,1,dur(t,leave=.7))
        with self.beat(n[1],"Replace a continuum with finite elements") as t:
            self.play(Transform(h,title("Divide the solid into triangles")),Transform(s,sub("175 nodes • 288 triangles")),run_time=.5)
            img=swap(self,img,full,value=0.,mode="mesh")
            anim(self,img,lambda f:full(f,"mesh"),0,1,dur(t,leave=1.))
class S2_Element(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Element"];h=title("Zoom into one triangle");s=sub("Three nodes, six displacement components")
        img=pic(element,value=0.);self.add(h,s,img)
        with self.beat(n[0],"Displacement → strain → stress") as t:
            e=at(eq(r"\boldsymbol{\varepsilon}=B\mathbf{u}_e,\quad\boldsymbol{\sigma}=D\boldsymbol{\varepsilon}",S.TEAL,.75),-.12,-2.05)
            self.play(Write(e),run_time=.9)
            anim(self,img,element,0,1,dur(t))
        with self.beat(n[1],"Element stiffness relates force to displacement") as t:
            self.play(FadeOut(e),Transform(h,title("One element, one matrix")),Transform(s,sub("Actual 6 × 6 stiffness matrix")),run_time=.5)
            img=swap(self,img,element,value=1.,mode="matrix")
            e=at(eq(r"K_e=tA B^{T}DB",S.YELLOW,.85),-.12,-2.05)
            self.play(Write(e),run_time=1.0)
class S3_Assemble(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Assemble"];h=title("Assemble the global system");s=sub("Elements contribute at shared nodes")
        img=pic(assembly,value=0.);self.add(h,s,img)
        with self.beat(n[0],"Add each actual element contribution") as t:
            anim(self,img,assembly,0,.04,2.3)
            anim(self,img,assembly,.04,1,dur(t,leave=.8))
        with self.beat(n[1],"Apply boundary conditions and solve") as t:
            self.play(Transform(h,title("Clamp one end. Load the other.")),Transform(s,sub("15 kN total transverse load")),run_time=.5)
            img=swap(self,img,full,value=0.,mode="boundary");self.wait(1.1)
            img=swap(self,img,full,value=1.,mode="boundary")
            f=at(eq(r"K_{ff}\mathbf{u}_f=\mathbf{F}_f",S.YELLOW,.9),-.12,-2.05)
            self.play(Write(f),run_time=1.)
class S4_Reveal(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Reveal"];h=title("The calculated stress field");s=sub("Linear elasticity • plane stress")
        img=pic(full,value=0.);self.add(h,s,img)
        with self.beat(n[0],"Von Mises equivalent stress") as t:
            anim(self,img,full,0,1,dur(t))
        with self.beat(n[1],"Actual movement: 0.986 mm"):
            self.play(Transform(s,sub("Displacement magnified ×500")),run_time=.5)
            self.wait(1)
        with self.beat(n[2],"The finite element method") as t:
            self.play(Transform(h,title("The finite element method")),Transform(s,sub("Geometry → equations → physics")),run_time=.6)
            anim(self,img,full,1,.15,dur(t,leave=.4,cap=3))
            anim(self,img,full,.15,1,2.)
