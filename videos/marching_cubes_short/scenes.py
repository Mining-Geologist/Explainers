"""Depth-sorted original 3D renderer with numerical cube patches.
One continuous visual construction, computed mesh and field.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.marching_cubes_short.narration import NARRATION
from videos.marching_cubes_short.model import *
from PIL import Image,ImageDraw
from math import sin,cos
NPIX=760
BG=(14,17,23,255)
B=np.array([50.,151,238])
Y=np.array([252.,182,62])
T=np.array([67.,212,191])
WHT=np.array([229.,239,248])
def proj(a,theta=.65,elev=.67,scale=186):
    a=np.asarray(a);x,y,z=np.moveaxis(a,-1,0)
    u=x*cos(theta)-y*sin(theta);q=x*sin(theta)+y*cos(theta)
    return np.stack([NPIX/2+scale*u,NPIX/2-scale*(z*cos(elev)-q*sin(elev)),q*cos(elev)+z*sin(elev)],axis=-1)
def rgba(c):return tuple(int(x) for x in np.clip(c,0,255))+(255,)
def dot(draw,p,col,r=8):
    x,y=p[:2]
    draw.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=BG)
    draw.ellipse((x-r,y-r,x+r,y+r),fill=rgba(col))
    draw.ellipse((x-r*.55,y-r*.58,x-r*.05,y-r*.08),fill=rgba(np.array(col)*.35+165))
def segment(draw,a,b,col,width=2):
    draw.line([tuple(a[:2]),tuple(b[:2])],fill=rgba(col),width=width)
def polygon(draw,p,col,edge=None):
    draw.polygon([tuple(q[:2]) for q in p],fill=rgba(col),outline=None if edge is None else rgba(edge))
def box_edges(draw,theta,extent=1.2,scale=186,col=(69,86,104)):
    p=proj((C*2-1)*extent,theta,scale=scale)
    for a,b in E:segment(draw,p[a],p[b],col,2)
    return p
def gridface(draw,theta,n=12,x=-1.2,col=(40,64,78)):
    for v in np.linspace(-1.2,1.2,n+1):
        for a,b in (((x,v,-1.2),(x,v,1.2)),((x,-1.2,v),(x,1.2,v))):
            p=proj([a,b],theta)
            segment(draw,*p,col,1)
def field_color(v):
    t=np.minimum(1,np.abs(v)/.12)
    return WHT*(1-t)+(Y if v>0 else B)*t
def slice_image(theta=.65,x=0.):
    im=Image.new("RGBA",(NPIX,NPIX),BG);d=ImageDraw.Draw(im)
    box_edges(d,theta)
    g=np.linspace(-1.2,1.2,37)
    yy,zz=np.meshgrid(g,g,indexing="ij");p=np.stack([np.full_like(yy,x),yy,zz],-1)
    q=np.stack([p[:-1,:-1],p[1:,:-1],p[1:,1:],p[:-1,1:]],2).reshape(-1,4,3)
    vals=field(q.mean(1));pp=proj(q,theta)
    for v,poly in zip(vals,pp):polygon(d,poly,field_color(v))
    gridface(d,theta,12,x,(57,75,92))
    return np.array(im)
def cube_image(theta=.65,mask=1<<6,stage=0):
    im=Image.new("RGBA",(NPIX,NPIX),BG);d=ImageDraw.Draw(im)
    p=(C*2-1)*.92;v=np.array([1. if mask&(1<<i) else -3. for i in range(8)])
    q=proj(p,theta,scale=250)
    # Far edges before geometry, near edges redrawn afterwards.
    for a,b in E:segment(d,q[a],q[b],(104,128,145),3)
    if stage>=1:
        for a,b in E:
            if v[a]*v[b]<0:segment(d,q[a],q[b],(241,208,113),6)
    tris=cell(p,v)
    if stage>=2:
        pp=proj(tris,theta,scale=250)
        for tri in sorted(pp,key=lambda a:a[:,2].mean()):polygon(d,tri,T*.76+30,(200,251,240))
    if stage>=1:
        for a,b in E:
            if v[a]*v[b]<0:
                z=p[a]+(-v[a]/(v[b]-v[a]))*(p[b]-p[a])
                dot(d,proj(z,theta,scale=250),WHT,10)
    for k in np.argsort(q[:,2]):dot(d,q[k],Y if v[k]>0 else B,13)
    return np.array(im)
def mesh_image(theta=.65,res=12,progress=1.,wire=True,grid=True):
    im=Image.new("RGBA",(NPIX,NPIX),BG);d=ImageDraw.Draw(im)
    if grid:
        box_edges(d,theta)
        gridface(d,theta,res,-1.2)
    tris,ids=(COARSE,COARSE_IDS) if res==12 else (FINE,FINE_IDS)
    # Show true grid cell scan order, not a clipped analytic torus.
    tris=tris[ids[:,0]<int(np.ceil(progress*res))]
    if len(tris):
        pp=proj(tris,theta)
        center=tris.mean(1)
        x,y,z=center.T;r=np.maximum(np.hypot(x,y),1e-8)
        normal=np.stack([(r-.72)*x/r,(r-.72)*y/r,z],-1)
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
        # Light in camera-relative coordinates, smooth analytic normals for shading.
        light=np.array([-.4*cos(theta)+.5*sin(theta),.4*sin(theta)+.5*cos(theta),.8])
        light/=np.linalg.norm(light)
        lum=.34+.66*np.maximum(0,normal@light)
        spec=np.maximum(0,normal@light)**22
        col=T[None,:]*lum[:,None]+spec[:,None]*55+13
        order=np.argsort(pp[:,:,2].mean(1))
        for i in order:polygon(d,pp[i],col[i],(34,83,88) if wire else None)
    if grid and progress<1:
        x=-1.2+2.4*progress
        gridface(d,theta,res,x,(116,153,177))
        p=proj(np.array([[x,-1.2,-1.2],[x,1.2,-1.2],[x,1.2,1.2],[x,-1.2,1.2],[x,-1.2,-1.2]]),theta)
        d.line([tuple(q[:2]) for q in p],fill=(185,218,235,255),width=3)
    return np.array(im)
def pic(fn,**kwargs):
    return ImageMobject(fn(**kwargs)).scale_to_fit_width(3.8).move_to([-.12,.30,0])
def swap(scene,img,fn,**kwargs):
    new=pic(fn,**kwargs)
    scene.play(FadeIn(new),run_time=.42)
    scene.remove(img)
    return new
def move(scene,img,fn,key,a,b,t,**kwargs):
    last=[None]
    def step(m,alpha):
        value=a+(b-a)*alpha
        if round(value,4)==last[0]:return
        last[0]=round(value,4)
        m.pixel_array[:]=fn(**dict(kwargs,**{key:value}))
    scene.play(UpdateFromAlphaFunc(img,step),run_time=t,rate_func=smooth)
def value_legend():
    return VGroup(at(label("Negative",24,S.BLUE,width=1.35),-.88,-1.96),
                  at(label("Positive",24,S.YELLOW,width=1.35),.64,-1.96))
class S1_Field(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Field"]
        h=title("A shape hiding in numbers")
        s=sub("No surface supplied")
        img=pic(mesh_image,theta=.65,res=24,wire=False,grid=False)
        with self.beat(n[0],"How does a surface emerge?") as t:
            self.add(img,h,s)
            move(self,img,mesh_image,"theta",.65,1.25,2.8,res=24,wire=False,grid=False)
            img=swap(self,img,slice_image,theta=1.25,x=-1.2)
            self.play(Transform(s,sub("A grid of scalar values")),run_time=.4)
            move(self,img,slice_image,"x",-1.2,1.2,max(3.,t.get_remaining_duration(-.4)),theta=1.25)
        with self.beat(n[1],"Find the zero boundary"):
            lg=value_legend()
            self.play(FadeIn(lg),run_time=.45)
            move(self,img,slice_image,"x",1.2,0.,3.6,theta=1.25)
            self.play(Transform(h,title("Zoom into a single cube")),FadeOut(lg),run_time=.6)
            img=swap(self,img,cube_image,theta=.65,mask=1<<6,stage=0)
class S2_Cube(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Cube"]
        h=title("Eight corners. Two signs.")
        s=sub("Compare values with zero")
        img=pic(cube_image,theta=.65,mask=0,stage=0)
        self.add(h,s,img)
        with self.beat(n[0],"Same sign? No triangles."):
            ct=card("0 triangles",-1.96,S.BLUE,30)
            self.play(FadeIn(ct),run_time=.5)
            move(self,img,cube_image,"theta",.65,.95,2.0,mask=0,stage=0)
            img=swap(self,img,cube_image,theta=.95,mask=1<<6,stage=0)
            self.play(Transform(ct,card("3 crossing edges",-1.96,S.YELLOW,30)),run_time=.5)
            img=swap(self,img,cube_image,theta=.95,mask=1<<6,stage=1)
        with self.beat(n[1],"Locate the crossing, not the midpoint"):
            self.play(FadeOut(img),FadeOut(ct),Transform(h,title("Where does zero occur?")),Transform(s,sub("Linear interpolation")),run_time=.55)
            a=np.array([-1.63,.56,0]);b=np.array([1.39,.56,0]);q=a+(b-a)*.25
            edge=Line(a,b,stroke_width=6,color=S.GREY)
            da=Dot(a,color=S.YELLOW,radius=.09);db=Dot(b,color=S.BLUE,radius=.09)
            va=at(label("+1",30,S.YELLOW,width=.6),a[0],1.10);vb=at(label("−3",30,S.BLUE,width=.6),b[0],1.10)
            self.play(Create(edge),GrowFromCenter(da),GrowFromCenter(db),FadeIn(va),FadeIn(vb),run_time=1.1)
            marker=Dot(q,color=S.WHITE,radius=.095)
            tracer=Line(a,q,color=S.YELLOW,stroke_width=7)
            zero=at(label("0",31,S.WHITE,width=.5),q[0],.02)
            self.play(Create(tracer),GrowFromCenter(marker),FadeIn(zero),run_time=1.3)
            formula=eq(r"t=\frac{0-1}{-3-1}=\frac14",S.WHITE,.9).move_to([-.12,-1.17,0])
            self.play(Write(formula),run_time=1.55)
            self.play(Flash(marker,color=S.WHITE,flash_radius=.22,line_length=.10),run_time=.7)
        with self.beat(n[2],"Connect crossing points"):
            self.play(*[FadeOut(x) for x in (edge,da,db,va,vb,marker,tracer,zero,formula)],Transform(h,title("A triangle appears")),Transform(s,sub("One inside corner")),run_time=.65)
            img=pic(cube_image,theta=.95,mask=1<<6,stage=1)
            self.play(FadeIn(img),run_time=.45)
            img=swap(self,img,cube_image,theta=.95,mask=1<<6,stage=2)
            ct=card("1 triangle",-1.96,S.TEAL,32)
            self.play(FadeIn(ct),run_time=.45)
            move(self,img,cube_image,"theta",.95,1.5,2.0,mask=1<<6,stage=2)
            img=swap(self,img,cube_image,theta=1.5,mask=(1<<6)|(1<<7),stage=2)
            self.play(Transform(s,sub("Two adjacent inside corners")),Transform(ct,card("2 triangles",-1.96,S.TEAL,32)),run_time=.6)
            move(self,img,cube_image,"theta",1.5,.65,2.2,mask=(1<<6)|(1<<7),stage=2)
class S3_March(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_March"]
        h=title("Repeat the same rule")
        s=sub("Eight binary corner labels")
        img=pic(cube_image,theta=.65,mask=1<<6,stage=2)
        self.add(h,s,img)
        with self.beat(n[0],"256 possible sign patterns"):
            ct=at(eq(r"2^8=256",S.YELLOW,.95),-.12,-1.97)
            self.play(Write(ct),run_time=1.)
            for mask in ((1<<6)|(1<<7),sum(1<<i for i in (4,5,6,7)),sum(1<<i for i in (5,6,7)),0):
                img=swap(self,img,cube_image,theta=.65,mask=mask,stage=2)
                self.wait(.55)
            self.play(Transform(s,sub("Choose the edge connections")),run_time=.45)
        with self.beat(n[1],"March through the grid") as t:
            self.play(FadeOut(ct),Transform(h,title("Now march through space")),Transform(s,sub("12 × 12 × 12 cubes")),run_time=.55)
            img=swap(self,img,mesh_image,theta=.65,res=12,progress=0.,wire=True,grid=True)
            move(self,img,mesh_image,"progress",0.,1.,max(4.,t.get_remaining_duration(-1.0)),theta=.65,res=12,wire=True,grid=True)
            self.play(FadeIn(card("720 triangles",-1.96,S.TEAL,32)),run_time=.5)
class S4_Reveal(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Reveal"]
        h=title("From numbers to geometry")
        s=sub("12 cubes along each axis")
        img=pic(mesh_image,theta=.65,res=12,wire=True,grid=False)
        ct=card("720 triangles",-1.96,S.TEAL,32)
        self.add(h,s,img,ct)
        with self.beat(n[0],"Increase the grid resolution"):
            move(self,img,mesh_image,"theta",.65,1.6,4.,res=12,wire=True,grid=False)
            img=swap(self,img,mesh_image,theta=1.6,res=24,wire=True,grid=False)
            self.play(Transform(s,sub("24 cubes along each axis")),Transform(ct,card("2,944 triangles",-1.96,S.TEAL,32)),run_time=.65)
            move(self,img,mesh_image,"theta",1.6,2.2,3.5,res=24,wire=True,grid=False)
        with self.beat(n[1],"The field becomes a surface") as t:
            self.play(Transform(h,title("Marching Cubes")),Transform(s,sub("A numerical approximation")),run_time=.65)
            img=swap(self,img,mesh_image,theta=2.2,res=24,wire=False,grid=False)
            move(self,img,mesh_image,"theta",2.2,5.5,max(5.,t.get_remaining_duration(-.5)),res=24,wire=False,grid=False)
