"""Original 2.5D sphere renderer for a short, continuous visual explanation.
Pillow orthographic projection, depth-sorted shaded spheres; exact model coordinates.
No external imagery or video assets.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.orange_sphere_packing_short.narration import NARRATION
from videos.orange_sphere_packing_short.model import LAYERS,TOTALS,H
from PIL import Image, ImageDraw
from functools import lru_cache
from math import sin,cos,sqrt,pi

W,IH=1000,1120
BG=(14,17,23,255)
ANGLE=24*pi/180
@lru_cache(maxsize=16)
def sphere(radius,kind=0):
    # Lambertian diffuse + small specular highlight, anti-aliased silhouette.
    d=2*radius+4
    yy,xx=np.mgrid[:d,:d]
    x=(xx-(d-1)/2)/radius
    y=-(yy-(d-1)/2)/radius
    rr=x*x+y*y
    z=np.sqrt(np.maximum(0,1-rr))
    light=np.clip(-.43*x+.48*y+.76*z,0,1)
    grain=.022*np.sin(xx*2.3+yy*1.7)*np.cos(yy*2.1)
    lum=.31+.69*light+grain
    spec=np.maximum(0,-.30*x+.38*y+.88*z)**24
    col=np.array([255,145,35] if kind==0 else [255,193,64],float)
    rgb=np.clip(lum[:,:,None]*col+spec[:,:,None]*np.array([45,40,27]),0,255)
    alpha=np.clip((1-np.sqrt(rr))*radius+.5,0,1)*255
    return Image.fromarray(np.dstack([rgb,alpha]).astype(np.uint8),"RGBA")
def canvas(points,box=False,scale=60.,center=(5,5,5),top=False):
    im=Image.new("RGBA",(W,IH),BG)
    draw=ImageDraw.Draw(im)
    cx,cy,cz=center
    def project(p):
        x,y,z=p[0]-cx,p[1]-cy,p[2]-cz
        if top:return (W/2+x*scale,IH/2-y*scale,z)
        u=(x-y)/sqrt(2)
        v=(x+y)*sin(ANGLE)/sqrt(2)+z*cos(ANGLE)
        dep=-(x+y)*cos(ANGLE)/sqrt(2)+z*sin(ANGLE)
        return W/2+u*scale,IH/2-v*scale,dep
    def edge(a,b,col,width=2):
        p,q=project(a),project(b)
        draw.line((p[0],p[1],q[0],q[1]),fill=col,width=width)
    if box:
        # Back outline first, foreground edges last; avoid glass obscuring oranges.
        corners=[(x,y,z) for x in (0,10) for y in (0,10) for z in (0,10)]
        for i,a in enumerate(corners):
            for b in corners[i+1:]:
                if sum(x!=y for x,y in zip(a,b))==1:edge(a,b,(58,74,89,255),2)
        for j in range(1,10):
            edge((j,0,0),(j,10,0),(26,36,46,255),1)
            edge((0,j,0),(10,j,0),(26,36,46,255),1)
    r=int(round(scale*.5))
    projected=[(*project(p[:3]),int(p[3]) if len(p)>3 else 0) for p in points]
    for x,y,dep,k in sorted(projected,key=lambda v:v[2]):
        ball=sphere(r,k)
        im.alpha_composite(ball,(round(x-ball.width/2),round(y-ball.height/2)))
    if box:
        for z in (0,10):
            for a,b in [((0,0,z),(10,0,z)),((0,0,z),(0,10,z)),((10,0,z),(10,10,z)),((0,10,z),(10,10,z))]:
                edge(a,b,(133,153,169,255),2)
        for x,y in ((0,0),(10,0),(0,10)):
            edge((x,y,0),(x,y,10),(133,153,169,255),2)
    return np.array(im)
def picture(arr):
    return ImageMobject(arr).scale_to_fit_width(3.74).move_to([-.12,.45,0])
def packed(kind,n):
    return picture(canvas([p for layer in LAYERS[kind][:n] for p in layer],box=True))
def support(kind,height):
    if kind==1:
        base=[(-.5,-.5,0),(.5,-.5,0),(-.5,.5,0),(.5,.5,0)]
        z=1/sqrt(2)
    else:
        base=[(-.5,-H/3,0),(.5,-H/3,0),(0,2*H/3,0)]
        z=sqrt(2/3)
    points=[(*p,0) for p in base]+[(0,0,z+height,1)]
    return picture(canvas(points,scale=260,center=(0,0,.6)))
def top_view(kind):
    # True footprint of the first layer; no box projection distortion.
    return picture(canvas([(*p,0) for p in LAYERS[kind][0]],scale=83,center=(5,5,0),top=True))
class S1_Packing(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Packing"]
        h=title("This box isn't full.")
        s=sub("A cube, 10 oranges wide",2.42,S.GREY)
        img=packed(0,0)
        counter=card("0 oranges",-1.94,S.ORANGE,38)
        self.add(h,s,img,counter)
        def swap(new,t=.22):
            nonlocal img
            # Crossfade opaque, same-position rendered snapshots.
            self.play(FadeIn(new),run_time=t)
            self.remove(img)
            img=new
        def info(txt,t=.25):
            self.play(Transform(s,sub(txt,2.42,S.GREY)),run_time=t)
        def count(txt,col=S.ORANGE,t=.22):
            self.play(Transform(counter,card(txt,-1.94,col,38)),run_time=t)
        def fill(kind,steps,t=.15):
            for k in steps:
                swap(packed(kind,k),t)
                count(f"{sum(map(len,LAYERS[kind][:k])):,} oranges",t=t)
        with self.beat(n[0],"The obvious arrangement"):
            fill(0,(1,2,4,6,8,10),.13)
            self.wait(.35)
            self.play(Indicate(counter,color=S.YELLOW,scale_factor=1.04),run_time=.5)
        with self.beat(n[1],"Let the next layer sink"):
            info("Four below, one above")
            swap(support(1,.55),.45)
            count("100 → 81 per layer",S.YELLOW,.3)
            for z in (.34,.16,0):swap(support(1,z),.18)
            self.play(Indicate(counter,color=S.YELLOW,scale_factor=1.04),run_time=.45)
        with self.beat(n[2],"More layers, more oranges"):
            info("13 alternating layers")
            fill(1,(1,2,4,7,10,13),.13)
            self.play(Indicate(counter,color=S.YELLOW,scale_factor=1.04),run_time=.5)
        with self.beat(n[3],"Try a honeycomb pattern"):
            info("Stagger the rows")
            swap(top_view(2),.5)
            count("105 / 104 per layer",S.YELLOW,.3)
            info("Three below, one above")
            swap(support(2,.45),.35)
            for z in (.22,0):swap(support(2,z),.2)
        with self.beat(n[4],"Same box. Better geometry."):
            info("12 honeycomb layers")
            fill(2,(1,3,6,9,12),.13)
            self.play(Transform(h,title("254 more oranges!")),Indicate(counter,color=S.YELLOW,scale_factor=1.04),run_time=.55)
