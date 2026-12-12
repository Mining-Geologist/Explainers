"""Original, deterministic cinematic sphere-tracing benchmark. Frame interface matches ExplainAI code mode.
No narration or publication. Real SDF samples, safe step lengths and CPU-rendered 3D rays.
"""
from functools import lru_cache
import numpy as np
from PIL import Image
import skia as sk
BG=(9,16,30);WHITE=(232,241,250);MUTED=(137,162,187);CYAN=(65,226,216);GOLD=(255,198,85);BLUE=(66,121,232);CORAL=(245,116,105)
DURATION=72.
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def mix(a,b,t):return (1-t)*a+t*b
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def sd2(p):
    # two disjoint circles, exact exterior distance to their union
    a=np.linalg.norm(p-[.75,.33],axis=-1)-.49
    b=np.linalg.norm(p-[1.65,-.67],axis=-1)-.43
    return np.minimum(a,b)
ORIGIN=np.array([-2.4,-.22]);TARGET=np.array([.80,.33]);DIR=norm(TARGET-ORIGIN)
def trace2(origin,direction,eps=.002):
    t=0.;points=[];lengths=[]
    for _ in range(60):
        p=origin+t*direction;d=float(sd2(p))
        points.append(p);lengths.append(d)
        if d<eps or t>6:break
        t+=d
    return np.array(points),np.array(lengths)
PTS,LENS=trace2(ORIGIN,DIR)
assert len(PTS)>1 and LENS[-1]<.002
assert np.allclose(np.linalg.norm(np.diff(PTS,axis=0),axis=1),LENS[:-1])
def sdf(p,ids=False):
    # Sphere, torus, rounded box, and plane: exact primitive SDFs.
    a=np.linalg.norm(p-np.array([-.91,.79,.06]),axis=-1)-.79
    q=p-np.array([.98,.91,.01]);tor=np.linalg.norm(np.stack([np.linalg.norm(q[..., [0,2]],axis=-1)-.68,q[...,1]],-1),axis=-1)-.225
    q=np.abs(p-np.array([.15,.45,-1.20]))-np.array([.43,.35,.40])
    box=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.max(q,axis=-1),0)-.095
    plane=p[...,1]
    allv=np.stack([a,tor,box,plane],-1)
    return np.argmin(allv,axis=-1) if ids else np.min(allv,axis=-1)
def camera(angle,aspect,w,h):
    eye=np.array([4.8*np.cos(angle),2.85,4.8*np.sin(angle)])
    forward=norm(np.array([0,.65,0])-eye);right=norm(np.cross(forward,[0,1,0]));up=np.cross(right,forward)
    x=(np.arange(w)+.5)/w*2-1;y=1-(np.arange(h)+.5)/h*2
    xx,yy=np.meshgrid(x,y)
    rays=norm(forward+xx[...,None]*right*.49*aspect+yy[...,None]*up*.49)
    return eye,rays
@lru_cache(maxsize=40)
def render3(angle,w,h):
    eye,rays=camera(angle,w/h,w,h);rr=rays.reshape(-1,3)
    t=np.zeros(len(rr));hit=np.zeros(len(rr),bool);active=np.ones(len(rr),bool);steps=np.zeros(len(rr),int)
    for _ in range(80):
        ii=np.flatnonzero(active)
        if not len(ii):break
        d=sdf(eye+t[ii,None]*rr[ii]);steps[ii]+=1
        found=d<.003;hit[ii[found]]=True
        active[ii[found]]=False;keep=ii[~found];t[keep]+=d[~found]
        active[keep[t[keep]>22]]=False
    sky=mix(np.array([11,20,36]),np.array([34,63,85]),np.clip(rr[:,1,None]+.4,0,1))
    ii=np.flatnonzero(hit);p=eye+t[ii,None]*rr[ii]
    if len(ii):
        e=np.eye(3)*.004
        n=norm(np.stack([sdf(p+u)-sdf(p-u) for u in e],-1))
        mat=sdf(p,True)
        palette=np.array([[52,212,202],[242,171,71],[126,110,233],[38,51,67]],float)
        light=norm(np.array([-.6,.85,.4]));diff=np.maximum(n@light,0)
        view=-rr[ii];half=norm(view+light);spec=np.maximum((n*half).sum(1),0)**38
        c=palette[mat]*(.30+.75*diff[:,None])+110*spec[:,None]
        # Light geometric checker grid only on the actual ground plane.
        floor=mat==3;grid=np.minimum(abs((p[:,0]+.5)%1-.5),abs((p[:,2]+.5)%1-.5))
        c[floor]+=np.where(grid[floor,None]<.025,14,0)
        # Actual shadow rays, starting just outside the hit surface.
        shadow=np.ones(len(ii));dist=np.full(len(ii),.02);on=np.ones(len(ii),bool)
        start=p+.008*n
        for _ in range(18):
            jj=np.flatnonzero(on)
            if not len(jj):break
            d=sdf(start[jj]+dist[jj,None]*light)
            shadow[jj]=np.minimum(shadow[jj],np.clip(9*d/np.maximum(dist[jj],.015),.15,1))
            dist[jj]+=np.maximum(d,.012)
            on[jj[(d<.002)|(dist[jj]>5)]]=False
        c*=.52+.48*shadow[:,None]
        fog=np.clip((t[ii,None]-5)/15,0,.8);sky[ii]=mix(c,sky[ii],fog)
    return np.uint8(np.clip(sky.reshape(h,w,3),0,255)),steps.reshape(h,w),hit.reshape(h,w)
def c(col,a=1):return sk.Color(*map(int,col),int(255*np.clip(a,0,1)))
@lru_cache(None)
def font(size,bold=False):
    face=sk.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf")
    return sk.Font(face,size)
def paint(col,a=1,width=0):
    p=sk.Paint(Color=c(col,a),AntiAlias=True)
    if width:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(width);p.setStrokeCap(sk.Paint.kRound_Cap)
    return p
class Ink:
    def __init__(self,w,h):
        self.w=w;self.h=h;self.s=sk.Surface(w,h);self.cv=self.s.getCanvas();self.cv.clear(c(BG));self.cv.scale(w/720,h/1280)
    def text(self,x,y,s,size=29,col=WHITE,bold=False,anchor="left",a=1):
        f=font(size,bold);tw=f.measureText(str(s))
        if anchor=="center":x-=tw/2
        if anchor=="right":x-=tw
        self.cv.drawString(str(s),x,y,f,paint(col,a))
    def line(self,a,b,col=MUTED,width=2,alpha=1):self.cv.drawLine(float(a[0]),float(a[1]),float(b[0]),float(b[1]),paint(col,alpha,width))
    def circle(self,p,r,col,a=1,width=0):
        if r>0:self.cv.drawCircle(float(p[0]),float(p[1]),float(r),paint(col,a,width))
    def rect(self,x,y,w,h,col,a=1):self.cv.drawRect(sk.Rect.MakeXYWH(x,y,w,h),paint(col,a))
    def image(self,a,x,y,w,h):
        # Explicit RGBA layout avoids native BGRA byte-order ambiguity.
        a=np.ascontiguousarray(np.dstack([a,np.full(a.shape[:2],255,np.uint8)]))
        img=sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType)
        self.cv.drawImageRect(img,sk.Rect.MakeXYWH(x,y,w,h),sk.SamplingOptions(sk.FilterMode.kLinear))
    def result(self):
        return np.ascontiguousarray(self.s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:,:,:3])
def heading(s,n,title,sub):
    s.text(44,62,f"VISUAL CURIOSITY   /   {n:02d}",19,CYAN,True)
    s.text(44,122,title,43,WHITE,True)
    s.text(44,167,sub,24,MUTED)
def footer(s,t,caption):
    s.text(360,1169,caption,25,WHITE,True,"center")
    s.rect(44,1220,632,4,(38,59,79));s.rect(44,1220,632*np.clip(t/DURATION,0,1),4,CYAN)
def pr(p,scale=125,center=(374,566)):return np.asarray(p)*[scale,-scale]+center
@lru_cache(maxsize=32)
def fieldimg():
    x=np.linspace(-2.72,2.72,640);y=np.linspace(2.30,-2.30,540);xx,yy=np.meshgrid(x,y);d=sd2(np.stack([xx,yy],-1))
    q=np.clip(np.abs(d)/1.25,0,1)[...,None]
    base=np.where((d<0)[...,None],np.array(CORAL),np.array(BLUE));rgb=mix(base*.72,np.array(BG),q*.84)
    edge=np.abs(d)<.015;rgb[edge]=CYAN
    # contours at signed 0.25 m levels
    contour=np.abs(d/.25-np.round(d/.25))<.028
    rgb[contour]=mix(rgb[contour],np.array(WHITE),.24)
    return np.uint8(np.clip(rgb,0,255))
def geometry(s,field_alpha=0.,scale=125,center=(374,566)):
    # Raster uses the same world projection as the subsequent circles/rays.
    if field_alpha>0:
        rgb=np.uint8(mix(np.array(BG),fieldimg(),field_alpha))
        s.image(rgb,center[0]-2.72*scale,center[1]-2.30*scale,5.44*scale,4.60*scale)
    for x in np.arange(-2.5,2.6,.5):s.line(pr([x,-2.1],scale,center),pr([x,2.1],scale,center),MUTED,1,.16)
    for y in np.arange(-2,2.1,.5):s.line(pr([-2.5,y],scale,center),pr([2.5,y],scale,center),MUTED,1,.16)
    for p,r in [([.75,.33],.49),([1.65,-.67],.43)]:
        s.circle(pr(p,scale,center),r*scale,CYAN,.18);s.circle(pr(p,scale,center),r*scale,CYAN,1,3)
def ray(s,a,b,col=GOLD,width=3,alpha=1):
    s.line(a,b,col,width,alpha)
    d=norm(np.asarray(b)-a);n=np.array([-d[1],d[0]])
    s.line(b,b-14*d+6*n,col,width,alpha);s.line(b,b-14*d-6*n,col,width,alpha)
def frame(t,width,height):
    s=Ink(width,height)
    if t<10:
        heading(s,1,"A world made of math","No polygon mesh. Only distance functions.")
        angle=.62+.12*smooth(t/10)
        rgb,steps,hit=render3(round(angle,2),320,400)
        s.image(rgb,0,214,720,900)
        s.text(44,1060,"Sphere  +  torus  +  box",27,CYAN,True)
        footer(s,t,"How does a ray find the surface?")
    elif t<23:
        u=(t-10)/13;heading(s,2,"Distance is a field","Every point stores its nearest signed distance.")
        geometry(s,smooth(u*3))
        # Moving probe samples the actual field and shows nearest-distance circle.
        p=np.array([-1.95+2.15*smooth(u),.48+.22*np.sin(u*4)])
        d=float(sd2(p));q=pr(p)
        s.circle(q,abs(d)*125,GOLD,.12);s.circle(q,abs(d)*125,GOLD,1,3)
        s.circle(q,8,GOLD);s.text(q[0]+12,q[1]-14,"p",25,GOLD,True)
        s.text(44,920,"d(p) = min(d₁(p), d₂(p))",36,WHITE,True)
        s.text(44,976,f"Distance at p: {d:+.3f} m",33,GOLD)
        footer(s,t,"The circle cannot cross the nearest surface.")
    elif t<40:
        u=(t-23)/17;heading(s,3,"Sphere tracing","Advance along the ray by the measured distance.")
        geometry(s,.23)
        # Show each exact sphere-tracing step in order, with actual intermediate radius.
        k=min(len(PTS)-1,int(u*len(PTS)));f=min(1,u*len(PTS)-k)
        for i in range(k):
            s.circle(pr(PTS[i]),max(0,LENS[i])*125,BLUE,.28,2);s.circle(pr(PTS[i]),5,MUTED)
        p=PTS[k];s.circle(pr(p),max(0,LENS[k])*125,GOLD,.13);s.circle(pr(p),max(0,LENS[k])*125,GOLD,.95,3)
        ray(s,pr(ORIGIN),pr(ORIGIN+DIR*4.8),MUTED,2,.7)
        q=p+DIR*max(0,LENS[k])*smooth(f)
        s.circle(pr(p),8,GOLD);s.circle(pr(q),6,CYAN)
        if k<len(PTS)-1:ray(s,pr(p),pr(PTS[k+1]),GOLD,3)
        s.text(44,906,"tₙ₊₁ = tₙ + d(o + tₙ r)",34,WHITE,True)
        s.text(44,964,f"Step {k+1:02d}    d = {LENS[k]:.4f} m",31,GOLD)
        s.text(44,1015,"Hit threshold: 0.002 m",25,MUTED)
        footer(s,t,"Large steps in empty space. Tiny steps near a surface.")
    elif t<50:
        u=(t-40)/10;heading(s,4,"One ray per pixel","Different rays take different numbers of steps.")
        geometry(s,.28)
        # 2D analogue of camera rays; hit points are computed, not drawn by hand.
        count=2+int(smooth(u)*39)
        for a in np.linspace(-.42,.42,41)[:count]:
            direction=norm([np.cos(a),np.sin(a)]);pts,dd=trace2(ORIGIN,direction)
            end=pts[-1];s.line(pr(ORIGIN),pr(end),CYAN if dd[-1]<.002 else MUTED,1.6,.60)
            if dd[-1]<.002:s.circle(pr(end),4,GOLD)
        s.circle(pr(ORIGIN),10,WHITE)
        s.text(44,929,f"{count} rays traced",39,CYAN,True)
        s.text(44,990,"Each ray has its own distance sequence.",25,MUTED)
        footer(s,t,"Now extend the same calculation to 3D.")
    else:
        u=(t-50)/22;heading(s,5,"From rays to a world","Real 3D signed-distance functions and surface normals.")
        angle=.58+1.25*smooth(u)
        rgb,steps,hit=render3(round(angle,2),320,400)
        heat=np.clip(steps/60,0,1)[...,None]
        hm=np.uint8(mix(np.array([16,39,75]),np.array([255,189,78]),heat))
        if u<.4:
            # Reveal the shaded surface progressively over the actual iteration-count map.
            f=smooth(u/.4);xx=np.arange(rgb.shape[1])[None,:,None]/rgb.shape[1]
            blend=np.clip((f-xx)*12+.5,0,1)
            view=np.uint8(mix(hm,rgb,blend));label="Iteration count → shaded surface"
        else:view=rgb;label="Surface normals, lighting and shadow rays"
        s.image(view,0,214,720,900)
        s.text(44,1060,label,25,CYAN,True)
        footer(s,t,"Distance → steps → intersections → image")
    return s.result()
