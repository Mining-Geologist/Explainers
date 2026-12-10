"""Data-driven edge flips, geometric explanation and a rotating TIN reveal."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.delaunay_triangulation_short.model import *
from videos.delaunay_triangulation_short.narration import NARRATION
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
N=760
BG=(14,17,23,255)
BLUE=np.array([55.,151,230]);GOLD=np.array([250.,190,68]);TEAL=np.array([70.,214,193]);WHITE=np.array([230.,241,247]);RED=np.array([242.,98,106]);MUTED=np.array([86.,113,135])
def rgba(c,a=255):return tuple(int(x) for x in np.clip(c,0,255))+(a,)
def font(n,b=True):
    f=Path("/usr/share/fonts/truetype/liberation2")/("LiberationSans-Bold.ttf" if b else "LiberationSans-Regular.ttf")
    if not f.exists():f=Path(str(f).replace("liberation2","liberation"))
    return ImageFont.truetype(str(f),n)
@lru_cache(None)
def ff(n,b=True):return font(n,b)
def txt(d,x,y,s,n=29,c=WHITE,anchor="mm"):
    d.text((x,y),str(s),font=ff(n),fill=rgba(c),anchor=anchor)
def line(d,a,b,c,w=3):
    d.line([tuple(a[:2]),tuple(b[:2])],fill=rgba(c),width=w)
def poly(d,q,c,edge=None):
    d.polygon([tuple(a[:2]) for a in q],fill=rgba(c),outline=None if edge is None else rgba(edge))
def dot(d,q,c=WHITE,r=6):
    x,y=q[:2]
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=BG)
    d.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c))
    if r>=6:d.ellipse((x-r*.55,y-r*.55,x,y),fill=rgba(WHITE))
def proj(p,scale=244,center=(380,365)):
    return np.asarray(p)*[scale,-scale]+center
def circle_draw(d,o,r,scale=244,center=(380,365),c=GOLD,w=4):
    x,y=proj(o,scale,center);r=r*scale
    d.ellipse((x-r,y-r,x+r,y+r),outline=rgba(c),width=w)
def triangle(d,q,fill,edge=MUTED,w=2):
    poly(d,q,fill)
    for i in range(3):line(d,q[i],q[(i+1)%3],edge,w)
def tint(t):
    a=min(angles(P[list(t)]))
    return np.array([63,28,40]) if a<12 else np.array([18,52,64])
def grid(d):
    for x in range(40,721,40):line(d,(x,50),(x,690),(25,39,49),1)
    for y in range(50,691,40):line(d,(40,y),(720,y),(25,39,49),1)
def mesh_image(mode="points",value=0):
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im);grid(d);q=proj(P)
    if mode=="points":
        for p in q[:int(np.clip(value,0,1)*len(P))]:dot(d,p,GOLD,7)
        return np.array(im)
    if mode=="build":
        i=min(len(BUILD)-1,int(value));ts=BUILD[i]
    elif mode=="flip":
        i=min(len(FLIPS),int(value));ts=HISTORY[i]
    elif mode=="final":ts=HISTORY[-1];i=len(FLIPS)
    else:ts=HISTORY[0];i=0
    for t in ts:triangle(d,q[list(t)],tint(t),BLUE*.55+20,2)
    if mode=="flip" and i<len(FLIPS):
        a,b,old,new=FLIPS[i];f=value-i
        # Each frame displays a valid triangulation; old/new diagonal emphasis
        # switches at its actual flip rather than sliding an invalid edge.
        if f<.52:
            for t in old:triangle(d,q[list(t)],(82,34,44),RED,2)
            line(d,q[a[0]],q[a[1]],RED,6)
        else:
            for t in new:triangle(d,q[list(t)],(23,84,76),TEAL,3)
            line(d,q[b[0]],q[b[1]],GOLD,6)
    for j,p in enumerate(q):
        dot(d,p,GOLD if mode=="build" and j==i+11 else WHITE,5)
    if mode=="flip":
        txt(d,380,712,f"Edge flips  {i:,} / {len(FLIPS)}",30,GOLD)
    elif mode=="build":
        txt(d,380,712,f"Points inserted  {min(i+12,len(P))} / {len(P)}",29,WHITE)
    elif mode=="final":
        txt(d,380,712,f"{len(FINAL)} triangles  •  all circles empty",29,TEAL)
    else:
        txt(d,380,712,"Valid connectivity, poor angles",29,RED)
    return np.array(im)
def local_image(stage=0,value=1.):
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im);grid(d)
    q=proj(Q,265,(380,350))
    ts=BEFORE if stage<=1 else AFTER
    for t in ts:triangle(d,q[list(t)],(28,57,70) if stage>=2 else (57,38,49),MUTED,3)
    if stage==1:
        o,r=circle(Q[list(BEFORE[0])]);circle_draw(d,o,r,265,(380,350),GOLD,5)
        line(d,q[0],q[2],RED,7)
        # Fourth point and center-to-point segment show the strict interior test.
        p=proj(o,265,(380,350));line(d,p,q[3],GOLD,3);dot(d,p,WHITE,5)
        txt(d,380,688,"Fourth point is inside",33,RED)
    elif stage==2:
        line(d,q[1],q[3],GOLD,8)
        # A short arc of emphasis across the newly connected endpoints.
        x=(q[1]+q[3])/2;dot(d,x,GOLD,8)
        txt(d,380,688,"Replace the diagonal",33,TEAL)
    elif stage==3:
        t=AFTER[min(1,int(value*2))]
        o,r=circle(Q[list(t)]);circle_draw(d,o,r,265,(380,350),TEAL,5)
        line(d,q[1],q[3],GOLD,7)
        txt(d,380,688,"Other point is outside",33,TEAL)
    elif stage==4:
        for j in (1,3):
            p=q[j];a=q[0]-p;b=q[2]-p
            aa=np.arctan2(a[1],a[0]);bb=np.arctan2(b[1],b[0]);delta=(bb-aa+np.pi)%(2*np.pi)-np.pi
            arc=[p+52*np.array([np.cos(a),np.sin(a)]) for a in np.linspace(aa,aa+delta,40)]
            d.line([tuple(z) for z in arc],fill=rgba(GOLD),width=6)
            x=p+86*np.array([np.cos(aa+delta/2),np.sin(aa+delta/2)])
            txt(d,*x,f"{angle(Q[0],Q[j],Q[2]):.1f}°",28,GOLD)
        line(d,q[0],q[2],RED,7)
        txt(d,380,688,f"Sum = {OPP:.1f}° > 180°",33,RED)
    else:
        line(d,q[0],q[2],RED,6)
    for j,p in enumerate(q):dot(d,p,RED if stage==1 and j==3 else WHITE,10)
    return np.array(im)
def terrain(value=0.,angle0=0.,elev=0.,query=False):
    im=Image.new("RGBA",(N,N),BG);d=ImageDraw.Draw(im)
    z=XYZ.copy();z[:,2]*=value
    a=angle0;ca,sa=np.cos(a),np.sin(a);ce,se=np.cos(elev),np.sin(elev)
    x,y,h=z.T;u=x*ca-y*sa;v=x*sa+y*ca
    p=np.stack([380+249*u,380-249*(v*ce+h*se),-v*se+h*ce],-1)
    tris=z[FINAL]
    n=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    light=np.array([-.32,.5,.8]);light/=np.linalg.norm(light)
    shade=.40+.60*np.maximum(0,n@light)
    high=np.clip(Z[FINAL].mean(1)/max(Z),0,1)
    base=TEAL[None,:]*(1-high[:,None])+GOLD[None,:]*high[:,None]
    selected=set(QUERY_TRI)
    for i in np.argsort(p[FINAL,2].mean(1)):
        t=FINAL[i];c=base[i]*shade[i]+12
        if query and set(t)==selected:c=GOLD
        triangle(d,p[t],c,(25,74,82),2)
    for i in np.argsort(p[:,2]):dot(d,p[i],WHITE,4)
    if query:
        q=BARY@p[QUERY_TRI];dot(d,q,GOLD,10)
        for i in QUERY_TRI:line(d,p[i],q,WHITE,2)
        txt(d,380,705,f"Interpolated height: {QUERY[2]:.3f}",30,GOLD)
    else:txt(d,380,705,"Same triangles  •  new heights",30,TEAL)
    return np.array(im)
def pic(fn,**kw):return ImageMobject(fn(**kw)).scale_to_fit_width(3.8).move_to([-.12,.28,0])
def swap(scene,img,fn,**kw):
    out=pic(fn,**kw);scene.play(FadeIn(out),run_time=.38);scene.remove(img);return out
def animate(scene,img,fn,a,b,seconds,**kw):
    last=[None]
    def update(m,alpha):
        v=a+(b-a)*alpha;k=round(v,4)
        if k==last[0]:return
        last[0]=k;m.pixel_array[:]=fn(v,**kw)
    scene.play(UpdateFromAlphaFunc(img,update),run_time=max(.5,seconds),rate_func=linear)
def dur(t,leave=.6,cap=18):return max(.5,min(cap,t.get_remaining_duration(-leave)))
class S1_Problem(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Problem"];h=title("Same points. Different mesh.");s=sub("Which connection is better?")
        img=pic(mesh_image,mode="initial")
        with self.beat(n[0],"The points are identical") as t:
            self.add(img,h,s)
            animate(self,img,lambda v:mesh_image("flip",v),0,len(FLIPS),dur(t,leave=1.0,cap=7))
            self.play(Transform(s,sub("A different set of edges")),run_time=.5)
        with self.beat(n[1],"A valid mesh can still have narrow triangles") as t:
            self.play(Transform(h,title("Start from scattered points")),Transform(s,sub("48 locations in a plane")),run_time=.5)
            img=swap(self,img,mesh_image,mode="points",value=0)
            animate(self,img,lambda v:mesh_image("points",v),0,1,2.)
            img=swap(self,img,mesh_image,mode="build",value=0)
            animate(self,img,lambda v:mesh_image("build",v),0,len(BUILD)-1,dur(t,leave=1.,cap=8))
            self.play(Transform(s,sub("Valid, but not yet Delaunay",col=S.RED)),run_time=.45)
class S2_Flip(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Flip"];h=title("The empty circle rule");s=sub("Three vertices define a circle")
        img=pic(local_image,stage=0);self.add(h,s,img)
        with self.beat(n[0],"No other point may lie inside") as t:
            img=swap(self,img,local_image,stage=1)
            self.play(Transform(s,sub("The fourth point violates the rule",col=S.RED)),run_time=.5)
        with self.beat(n[1],"Flip the shared edge") as t:
            self.play(Transform(h,title("One diagonal must change")),Transform(s,sub("Same four vertices")),run_time=.5)
            img=swap(self,img,local_image,stage=2)
            img=swap(self,img,local_image,stage=3,value=0)
            self.wait(1.2)
            img=swap(self,img,local_image,stage=3,value=1)
            self.play(Transform(s,sub("Both new circumcircles pass",col=S.TEAL)),run_time=.5)
        with self.beat(n[2],"Opposite angles reveal an illegal edge") as t:
            self.play(Transform(h,title("A quick geometric test")),Transform(s,sub("Opposite angles on the old diagonal")),run_time=.5)
            img=swap(self,img,local_image,stage=4)
            formula=at(eq(r"\alpha+\beta>180^\circ",S.YELLOW,.9),-.12,-1.96)
            self.play(Write(formula),run_time=1.2)
            self.wait(1.0)
            img=swap(self,img,local_image,stage=2)
            self.play(FadeOut(formula),run_time=.4)
class S3_Repair(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Repair"];h=title("Repair the whole mesh");s=sub("Red: illegal  •  Gold: replacement")
        img=pic(mesh_image,mode="flip",value=0);self.add(h,s,img)
        with self.beat(n[0],"Actual computed Lawson edge flips") as t:
            animate(self,img,lambda v:mesh_image("flip",v),0,3,4.0)
            animate(self,img,lambda v:mesh_image("flip",v),3,65,dur(t,leave=.5,cap=13))
        with self.beat(n[1],"Every final triangle passes the circle test") as t:
            animate(self,img,lambda v:mesh_image("flip",v),65,len(FLIPS),dur(t,leave=3.2,cap=12))
            img=swap(self,img,mesh_image,mode="final",value=1)
            self.play(Transform(s,sub("Delaunay triangulation",col=S.TEAL)),run_time=.5)
            stat=card(f"{len(FLIPS)} flips  •  {len(FINAL)} triangles",-1.99,S.TEAL,28)
            self.play(FadeIn(stat),run_time=.5)
class S4_Terrain(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Terrain"];h=title("Lift the points into 3D");s=sub("Keep the horizontal connectivity")
        img=pic(terrain,value=0.,angle0=0.,elev=0.);self.add(h,s,img)
        with self.beat(n[0],"A triangulated irregular network") as t:
            animate(self,img,lambda f:terrain(value=f,angle0=.55*f,elev=.92*f),0,1,dur(t,leave=.8,cap=12))
            self.play(Transform(s,sub("A real piecewise planar surface")),run_time=.5)
        with self.beat(n[1],"Points → triangles → terrain") as t:
            self.play(Transform(h,title("Interpolate inside a triangle")),run_time=.5)
            animate(self,img,lambda a:terrain(value=1.,angle0=a,elev=.92,query=True),.55,1.4,4.)
            f=at(eq(r"z=\lambda_1z_1+\lambda_2z_2+\lambda_3z_3",S.WHITE,.75),-.12,-1.98)
            self.play(Write(f),run_time=.8)
            self.play(Transform(h,title("Delaunay triangulation")),Transform(s,sub("Geometry from scattered points")),run_time=.5)
            self.play(FadeOut(f),run_time=.4)
            animate(self,img,lambda a:terrain(value=1.,angle0=a,elev=.92),1.4,4.4,dur(t,cap=14))
