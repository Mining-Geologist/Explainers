"""Continuous camera projection, shaded numerical mesh, real field slices.
Pillow rasterization keeps a dense 3D scene smooth on the Cairo backend.
All geometry is computed from the RBF model, not a scripted surface.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.rbf_isosurface_short.narration import NARRATION
from videos.rbf_isosurface_short.model import *
from PIL import Image,ImageDraw
from math import sin,cos
from functools import lru_cache
CANVAS=760
BG=(14,17,23,255)
BLUE=np.array([43,148,236.])
GOLD=np.array([253,181,54.])
WHITE=np.array([220,235,242.])
def color(v):
    t=min(1.,abs(float(v)))
    return tuple(np.uint8(WHITE*(1-t)+(GOLD if v>=0 else BLUE)*t))
def project(a,angle,elev=.49):
    a=np.asarray(a)
    x,y,z=np.moveaxis(a,-1,0)
    u=x*cos(angle)-y*sin(angle)
    q=x*sin(angle)+y*cos(angle)
    v=z*cos(elev)-q*sin(elev)
    dep=q*cos(elev)+z*sin(elev)
    return np.stack([CANVAS/2+u*181,CANVAS/2-v*181,dep],axis=-1)
corners=np.array([(x,y,z) for x in (-1.2,1.2) for y in (-1.2,1.2) for z in (-1.2,1.2)])
EDGES=[(i,j) for i in range(8) for j in range(i+1,8) if np.count_nonzero(corners[i]!=corners[j])==1]
@lru_cache(maxsize=80)
def sliced(x):
    grid=np.linspace(-1.2,1.2,29)
    y,z=np.meshgrid(grid,grid,indexing="ij")
    v=np.stack([np.full_like(y,x),y,z],axis=-1)
    a=v[:-1,:-1];b=v[1:,:-1];c=v[1:,1:];d=v[:-1,1:]
    quads=np.stack([a,b,c,d],axis=2).reshape(-1,4,3)
    vals=field(quads.mean(axis=1))
    return quads,vals
def render(angle=.64,mode="points",level=0.,slice_x=0.,reveal=1.,plane_tilt=0.,show_points=True,wire=False):
    im=Image.new("RGBA",(CANVAS,CANVAS),BG)
    draw=ImageDraw.Draw(im)
    c=project(corners,angle)
    for i,j in EDGES:
        draw.line([tuple(c[i,:2]),tuple(c[j,:2])],fill=(52,68,82,255),width=2)
    # Sort surface facets and observations together by camera depth.
    items=[]
    if mode=="plane":
        a=np.linspace(-1.2,1.2,13)
        xy=np.stack(np.meshgrid(a,a,indexing="ij"),-1)
        z=plane_tilt*xy[:,:,0]
        v=np.dstack([xy,z])
        polys=np.stack([v[:-1,:-1],v[1:,:-1],v[1:,1:],v[:-1,1:]],axis=2).reshape(-1,4,3)
        pc=project(polys,angle)
        for q in pc:items.append((q[:,2].mean(),"poly",q[:,:2],(72,98,117),None))
    if mode=="slice":
        quads,vals=sliced(round(slice_x,2))
        pc=project(quads,angle)
        for q,v in zip(pc,vals):items.append((q[:,2].mean(),"poly",q[:,:2],color(v),None))
    if mode=="surface":
        tris=mesh(round(level,3))
        # Reveal actual triangles from left to right.
        tris=tris[tris.mean(axis=1)[:,0]<=-1.21+2.43*reveal]
        pc=project(tris,angle)
        normal=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-12)
        light=np.array([-.38,-.5,.78]);light/=np.linalg.norm(light)
        shade=.48+.52*np.abs(normal@light)
        base=np.array([92,214,198.]) if abs(level)<.0005 else (BLUE if level<0 else GOLD)
        colors=np.clip(base[None,:]*shade[:,None]+20,0,255).astype(np.uint8)
        for q,col in zip(pc,colors):items.append((q[:,2].mean(),"poly",q[:,:2],tuple(col), (39,88,94) if wire else None))
    if show_points:
        for q,d in zip(project(P,angle),D):
            items.append((q[2],"dot",q[:2],tuple((GOLD if d>0 else BLUE).astype(int)),None))
    for _,kind,q,col,outline in sorted(items,key=lambda k:k[0]):
        if kind=="poly":
            coords=[tuple(x) for x in q]
            draw.polygon(coords,fill=tuple(int(x) for x in col)+(255,),outline=outline)
        else:
            x,y=q;r=8
            draw.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=(14,17,23,255))
            draw.ellipse((x-r,y-r,x+r,y+r),fill=col+(255,))
            draw.ellipse((x-4,y-5,x,y-1),fill=(240,246,252,255))
    return np.array(im)
def picture(**kwargs):
    return ImageMobject(render(**kwargs)).scale_to_fit_width(3.80).move_to([-.12,.34,0])
def animate_view(scene,img,start,end,seconds,**fixed):
    # Continuous motion; update image pixels in place while maintaining layout.
    last=[None]
    def update(m,alpha):
        value=start+(end-start)*alpha
        key=round(value,3)
        if key==last[0]:return
        last[0]=key
        args=dict(fixed)
        args[args.pop("vary")]=value
        m.pixel_array[:]=render(**args)
    scene.play(UpdateFromAlphaFunc(img,update),run_time=seconds,rate_func=smooth)
def swap(scene,img,**kwargs):
    new=picture(**kwargs)
    scene.play(FadeIn(new),run_time=.42)
    scene.remove(img)
    return new
def legend():
    b=at(label("−1",30,S.BLUE,weight="BOLD"),-.88,-1.96)
    g=at(label("+1",30,S.YELLOW,weight="BOLD"),.64,-1.96)
    return VGroup(b,g)
class S1_Problem(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Problem"]
        h=title("Can math separate these?")
        s=sub("50 scattered observations")
        img=picture(angle=.64)
        with self.beat(n[0],"A plane cannot separate them"):
            self.add(img)
            self.play(FadeIn(h),FadeIn(s),run_time=.6)
            animate_view(self,img,.64,1.05,3.1,vary="angle",mode="points")
            img=swap(self,img,angle=1.05,mode="plane")
            animate_view(self,img,0.,.48,2.6,vary="plane_tilt",angle=1.05,mode="plane")
            animate_view(self,img,.48,-.42,2.6,vary="plane_tilt",angle=1.05,mode="plane")
            self.play(Transform(s,sub("A flat plane fails",2.42,S.RED)),run_time=.5)
        with self.beat(n[1],"Assign a value to each sample"):
            img=swap(self,img,angle=1.05)
            self.play(FadeIn(legend()),Transform(s,sub("Blue = negative • Gold = positive")),run_time=.7)
            animate_view(self,img,1.05,.64,4.2,vary="angle",mode="points")
            self.play(Transform(h,title("Find where the sign changes")),run_time=.7)
class S2_Basis(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Basis"]
        h=title("One point, one influence")
        s=sub("A Gaussian radial basis function")
        ax=axes([-2,2,1],[-1.3,1.3,.5],y=.35,h=2.85,w=3.33)
        xx=np.linspace(-2,2,151)
        # Standalone 1D example, two sites, exact weights.
        aa=np.exp(-((xx+.7)/L)**2);bb=np.exp(-((xx-.7)/L)**2)
        wt=1/(1-np.exp(-(1.4/L)**2))
        a=lineplot(ax,xx,-wt*aa,S.BLUE,4);b=lineplot(ax,xx,wt*bb,S.YELLOW,4)
        sm=lineplot(ax,xx,wt*(bb-aa),S.TEAL,5)
        p1=Dot(ax.c2p(-.7,-1),color=S.BLUE,radius=.065)
        p2=Dot(ax.c2p(.7,1),color=S.YELLOW,radius=.065)
        self.add(h,s,ax)
        with self.beat(n[0],"Influence depends on distance"):
            self.play(GrowFromCenter(p1),Create(a),run_time=1.7)
            rings=VGroup(*[Circle(radius=r,color=S.BLUE,stroke_width=2,stroke_opacity=o).move_to([-.12,-1.9,0]) for r,o in ((.10,1),(.22,.65),(.34,.38))])
            self.play(LaggedStart(*[Create(x) for x in rings],lag_ratio=.25),run_time=1.2)
            self.play(Indicate(p1,color=S.BLUE),run_time=.75)
            self.play(FadeOut(rings),run_time=.4)
        with self.beat(n[1],"Opposite contributions can cancel"):
            self.play(GrowFromCenter(p2),Create(b),run_time=1.55)
            self.play(Transform(h,title("Add the weighted functions")),run_time=.55)
            self.play(Create(sm),a.animate.set_stroke(opacity=.35),b.animate.set_stroke(opacity=.35),run_time=2)
            cross=Dot(ax.c2p(0,0),color=S.WHITE,radius=.075)
            self.play(GrowFromCenter(cross),Flash(cross,color=S.WHITE,flash_radius=.24,line_length=.11),run_time=.8)
            t=at(label("Zero crossing",30,S.TEAL,weight="BOLD"),-.12,-1.82)
            self.play(FadeIn(t),run_time=.5)
        with self.beat(n[2],"Solve the weights together"):
            self.play(FadeOut(ax),FadeOut(a),FadeOut(b),FadeOut(sm),FadeOut(p1),FadeOut(p2),FadeOut(cross),FadeOut(t),Transform(h,title("From 2 points to 50")),Transform(s,sub("Match all observed values")),run_time=.75)
            matrix=eq(r"\mathbf{K}\mathbf{w}=\mathbf{d}",S.WHITE,1.05).move_to([-.12,1.3,0])
            formula=eq(r"f(\mathbf{x})=\sum_i w_i e^{-\|\mathbf{x}-\mathbf{x}_i\|^2/\ell^2}",S.TEAL,.85).move_to([-.12,-.02,0])
            result=at(label("50 weights solved",30,S.YELLOW,weight="BOLD"),-.12,-1.65)
            self.play(Write(matrix),run_time=1.2)
            self.play(Write(formula),run_time=2.0)
            self.play(FadeIn(result),run_time=.65)
            self.play(Indicate(formula,color=S.TEAL,scale_factor=1.035),run_time=.65)
class S3_Field(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Field"]
        h=title("See the invisible field")
        s=sub("A slice through the computed volume")
        img=picture(angle=.65,mode="slice",slice_x=-1.2)
        self.add(h,s,img)
        with self.beat(n[0],"Every location has a number"):
            animate_view(self,img,-1.2,1.2,8.0,vary="slice_x",angle=.65,mode="slice")
            animate_view(self,img,1.2,0.,3.5,vary="slice_x",angle=.65,mode="slice")
            lg=legend()
            self.play(FadeIn(lg),run_time=.6)
        with self.beat(n[1],"Same value, different surfaces"):
            self.play(FadeOut(lg),Transform(h,title("What is an isosurface?")),Transform(s,sub("A surface of equal field values")),run_time=.7)
            img=swap(self,img,angle=.65,mode="surface",level=-.12)
            lv=card("f(x) = −0.12",-1.96,S.BLUE,30)
            self.play(FadeIn(lv),run_time=.5)
            self.play(FadeOut(lv),run_time=.25)
            animate_view(self,img,-.12,.12,5.2,vary="level",angle=.65,mode="surface")
            lv=card("f(x) = +0.12",-1.96,S.YELLOW,30)
            self.play(FadeIn(lv),run_time=.35)
            self.play(Transform(lv,card("Choose the boundary: 0",-1.96,S.TEAL,28)),run_time=.55)
class S4_Reveal(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_Reveal"]
        h=title("Extract the zero isosurface")
        s=sub("Interpolate grid-edge crossings")
        img=picture(angle=.65,mode="surface",level=0.,reveal=0.,wire=True)
        self.add(h,s,img)
        with self.beat(n[0],"Where f(x) = 0"):
            animate_view(self,img,0.,1.,5.5,vary="reveal",angle=.65,mode="surface",level=0.,wire=True)
            self.play(Transform(s,sub("A triangulated implicit boundary")),run_time=.6)
            img=swap(self,img,angle=.65,mode="surface")
            animate_view(self,img,.65,2.75,7.0,vary="angle",mode="surface")
            self.play(Transform(h,title("Geometry emerges from a field")),Transform(s,sub("A model, not a unique truth")),run_time=.65)
            animate_view(self,img,2.75,3.7,4.0,vary="angle",mode="surface",show_points=True)
