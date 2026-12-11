"""Original SPH visualization; all motion from the computed dam-break frames."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.smoothed_particle_hydrodynamics_short.model import *
from videos.smoothed_particle_hydrodynamics_short.narration import NARRATION
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
from functools import lru_cache
CANVAS=760
BG=(14,17,23,255)
WHITE=np.array([230,241,248]);TEAL=np.array([63,224,214]);BLUE=np.array([43,119,221]);GOLD=np.array([252,190,63]);DIM=np.array([70,96,116]);RED=np.array([241,111,98])
def rgba(c,a=255):return tuple(int(x) for x in np.clip(c,0,255))+(a,)
@lru_cache(None)
def font(n):
    p=Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf")
    if not p.exists():p=Path(str(p).replace("liberation2","liberation"))
    return ImageFont.truetype(str(p),n)
def txt(d,x,y,s,n=26,c=WHITE,anchor="mm"):
    d.text((x,y),str(s),font=font(n),fill=rgba(c),anchor=anchor)
def line(d,a,b,c=DIM,w=2):d.line([tuple(a),tuple(b)],fill=rgba(c),width=w)
def dot(d,p,c,r=5,gloss=True):
    x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=rgba(c))
    if gloss and r>=4:d.ellipse((x-r*.5,y-r*.65,x+r*.05,y-r*.1),fill=rgba(np.asarray(c)*.55+WHITE*.45))
def arrow(d,a,b,c=GOLD,w=4):
    a=np.asarray(a);b=np.asarray(b);u=b-a;l=np.linalg.norm(u)
    if l<3:return
    u=u/l;n=np.array([-u[1],u[0]])
    line(d,a,b,c,w);d.polygon([tuple(b),tuple(b-12*u+5*n),tuple(b-12*u-5*n)],fill=rgba(c))
def speedcolor(v):
    f=np.clip(v/4,0,1)
    return BLUE*(1-f)+TEAL*f
def field_layer(f):
    # Visual particle occupancy field, not an extra physical simulation.
    nx,ny=320,230
    a,_,_=np.histogram2d(f[:,1],f[:,0],bins=(ny,nx),range=((0,HEIGHT),(0,WIDTH)))
    z=gaussian_filter(a,2.6);z=z[::-1]
    gy,gx=np.gradient(z);shade=np.clip(.70+3*(-gx+gy),.45,1.15)
    alpha=np.clip((z-.013)/.075,0,1)
    rgb=(np.array([32.,159.,203.])*shade[:,:,None]+np.array([8,12,16]))*alpha[:,:,None]+np.array(BG[:3])*(1-alpha[:,:,None])
    return Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((672,480),Image.Resampling.BICUBIC)
def tank(t=0.,mode="speed",track=False,blend=0.):
    f=sample(t);p=f[:,:2];v=f[:,2:4];rho=f[:,4]
    im=Image.new("RGBA",(CANVAS,CANVAS),BG);d=ImageDraw.Draw(im)
    sc=240;left,bottom=44,620
    def proj(x):return np.asarray(x)*[sc,-sc]+[left,bottom]
    for x in np.linspace(0,WIDTH,15):line(d,proj([x,0]),proj([x,HEIGHT]),(24,40,54),1)
    for y in np.linspace(0,HEIGHT,11):line(d,proj([0,y]),proj([WIDTH,y]),(24,40,54),1)
    if blend>0:
        field=field_layer(f).convert("RGBA")
        region=im.crop((left,bottom-480,left+672,bottom))
        im.paste(Image.blend(region,field,float(np.clip(blend,0,1))),(left,bottom-480))
        d=ImageDraw.Draw(im)
    q=proj(p);sp=np.linalg.norm(v,axis=1)
    for j in np.argsort(p[:,1]):
        if mode=="density":
            k=np.clip((rho[j]-850)/300,0,1);co=BLUE*(1-k)+GOLD*k
        else:co=speedcolor(sp[j])
        if blend>.01:co=co*(1-.63*blend)+np.array([30,110,143])*.63*blend
        dot(d,q[j],co,4.3 if blend<.7 else 2.6,blend<.65)
    for a,b in [([0,HEIGHT],[0,0]),([0,0],[WIDTH,0]),([WIDTH,0],[WIDTH,HEIGHT])]:line(d,proj(a),proj(b),WHITE,4)
    if track:
        i=demo()[1];dot(d,q[i],GOLD,9);vv=v[i]*18
        arrow(d,q[i],q[i]+vv*[1,-1],GOLD)
        txt(d,q[i,0]+12,q[i,1]-20,"i",24,GOLD,anchor="lm")
    txt(d,44,76,f"t = {t:.2f} s",28,WHITE,anchor="lm")
    txt(d,716,76,f"{N:,} particles",28,TEAL,anchor="rm")
    txt(d,380,662,"Density" if mode=="density" else "Particle speed",26,WHITE)
    for j in range(160):
        f0=j/159
        c=BLUE*(1-f0)+GOLD*f0 if mode=="density" else speedcolor(f0*4)
        d.rectangle((114+3*j,689,117+3*j,707),fill=rgba(c))
    txt(d,114,729,"850" if mode=="density" else "0",22,DIM)
    txt(d,594,729,"1150 kg/m³" if mode=="density" else "4 m/s+",22,DIM)
    return np.asarray(im)
def closeup(value=0.,mode="density"):
    f,i,ix,dist,con,rho,pressure,pa,total=demo()
    p=f[:,:2];v=f[:,2:4];center=p[i]
    im=Image.new("RGBA",(CANVAS,CANVAS),BG);d=ImageDraw.Draw(im)
    sc=245/H;origin=np.array([380.,305.]);q=(p-center)*[sc,-sc]+origin
    x,y=origin;r=H*sc
    d.ellipse((x-r,y-r,x+r,y+r),fill=(19,39,52,255),outline=rgba(TEAL),width=4)
    visible=np.flatnonzero(np.linalg.norm(p-center,axis=1)<H*1.35)
    for j in visible:
        if j not in ix:dot(d,q[j],DIM,7,False)
    cnt=min(len(ix),int(np.clip(value,0,1)*len(ix)+1e-9))
    if mode=="neighbors":cnt=len(ix)
    if mode in ("pressure","viscosity","gravity"):cnt=len(ix)
    for k,j in enumerate(ix):
        if j==i:continue
        weight=con[k]/con[0]
        c=BLUE*(1-weight)+GOLD*weight
        if mode in ("density","neighbors"):
            line(d,origin,q[j],c if k<cnt else DIM,3 if k<cnt else 1)
        dot(d,q[j],c if k<cnt else DIM,10+5*weight)
        if mode=="pressure":
            # Pair acceleration on i points away from j. Show direction on
            # each neighbor toward i, with a common display scaling.
            a=pa[k];u=a/ max(np.linalg.norm(a),1e-12)
            if np.linalg.norm(a)>1e-5:arrow(d,origin+u*[30,-30],origin+u*[86,-86],RED,3)
        elif mode=="viscosity":
            vv=v[j]*[1,-1];arrow(d,q[j],q[j]+vv*25,BLUE,3)
    dot(d,origin,GOLD,16)
    txt(d,origin[0]+25,origin[1]-23,"i",30,GOLD,anchor="lm")
    if mode=="density":
        txt(d,380,590,f"Terms summed: {cnt} / {len(ix)}",28,WHITE)
        txt(d,380,646,f"Density = {con[:cnt].sum():.1f} kg/m³",34,TEAL)
        txt(d,380,704,f"Self contribution = {con[0]:.1f}",25,DIM)
    elif mode=="neighbors":
        txt(d,380,590,f"{len(ix)-1} neighbors + self",32,WHITE)
        txt(d,380,651,f"Support radius = {H:.2f} m",27,TEAL)
        txt(d,380,707,"Closer neighbors receive more weight",24,DIM)
    elif mode=="pressure":
        txt(d,380,590,f"Density: {rho:.1f} kg/m³",29,TEAL)
        txt(d,380,650,f"Pressure: {pressure/1000:.1f} kPa",33,RED)
        txt(d,380,709,"Pressure contributions on particle i",25,DIM)
    elif mode=="viscosity":
        arrow(d,origin,origin+v[i]*[25,-25],GOLD,4)
        txt(d,380,625,"Velocity differences drive viscosity",28,WHITE)
    else:
        arrow(d,origin,origin+[0,115],GOLD,6)
        txt(d,380,625,"Gravity: 9.81 m/s² downward",30,GOLD)
    return np.asarray(im)
def pic(fn,**kw):return ImageMobject(fn(**kw)).scale_to_fit_width(3.75).move_to([-.12,.27,0])
def swap(scene,img,fn,**kw):
    out=pic(fn,**kw);scene.play(FadeIn(out),run_time=.35);scene.remove(img);return out
def anim(scene,img,fn,a,b,seconds):
    last=[None]
    def update(m,alpha):
        x=a+(b-a)*alpha;k=round(x,5)
        if k==last[0]:return
        last[0]=k;m.pixel_array[:]=fn(x)
    scene.play(UpdateFromAlphaFunc(img,update),run_time=max(.5,seconds),rate_func=linear)
def dur(t,leave=.6,cap=22):return max(.5,min(cap,t.get_remaining_duration(-leave)))
class S1_Flow(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Flow"];h=title("Water made of particles");s=sub("A numerical dam-break simulation")
        img=pic(tank,t=.15)
        with self.beat(n[0],"1,200 moving particles") as t:
            self.add(h,s,img)
            anim(self,img,lambda x:tank(x,blend=.23),.15,3.4,dur(t,leave=.6))
        with self.beat(n[1],"Follow a single particle") as t:
            self.play(Transform(h,title("A fluid without a fixed grid")),Transform(s,sub("Position • velocity • mass")),run_time=.5)
            img=swap(self,img,tank,t=0.,track=True)
            anim(self,img,lambda x:tank(x,track=True),0,.45,dur(t,leave=1.,cap=8))
            img=swap(self,img,closeup,value=1.,mode="neighbors")
class S2_Density(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S2_Density"];h=title("Look at its neighborhood");s=sub("Compact support: nearby particles only")
        img=pic(closeup,value=1.,mode="neighbors");self.add(h,s,img)
        with self.beat(n[0],"Closer particles count more") as t:
            f=at(eq(r"W(r,h)=0\quad(r\geq h)",S.TEAL,.9),-.12,-2.07)
            self.play(Write(f),run_time=1.1)
            self.wait(1.4)
        with self.beat(n[1],"Sum the actual weighted masses") as t:
            self.play(FadeOut(f),Transform(h,title("Calculate local density")),Transform(s,sub("Wendland smoothing kernel")),run_time=.5)
            img=swap(self,img,closeup,value=0.)
            e=at(eq(r"\rho_i=\sum_j m_j W(r_{ij},h)",S.YELLOW,.91),-.12,-2.07)
            self.play(Write(e),run_time=.9)
            anim(self,img,closeup,0,1,dur(t))
class S3_Forces(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S3_Forces"];h=title("Pressure resists compression");s=sub("A weakly compressible SPH model")
        img=pic(closeup,value=1.,mode="pressure");self.add(h,s,img)
        with self.beat(n[0],"Higher density → higher pressure") as t:
            e=at(eq(r"p_i=c^2\max(\rho_i-\rho_0,0)",S.YELLOW,.8),-.12,-2.07)
            self.play(Write(e),run_time=1.1)
            self.wait(1.4)
            f=at(eq(r"\mathbf{a}_i^p=-\sum_jm_j\left(\frac{p_i}{\rho_i^2}+\frac{p_j}{\rho_j^2}\right)\nabla_i W",S.WHITE,.7),-.12,-2.07)
            self.play(ReplacementTransform(e,f),run_time=.9)
        with self.beat(n[1],"Viscosity, gravity and boundaries") as t:
            self.play(FadeOut(f),Transform(h,title("Add the other forces")),Transform(s,sub("Neighbor velocities and gravity")),run_time=.5)
            img=swap(self,img,closeup,value=1.,mode="viscosity");self.wait(2.0)
            img=swap(self,img,closeup,value=1.,mode="gravity");self.wait(1.6)
            img=swap(self,img,tank,t=.8,track=True)
        with self.beat(n[2],"All particles update together") as t:
            self.play(Transform(h,title("Advance one time step")),Transform(s,sub("Rebuild neighbors every millisecond")),run_time=.5)
            e=at(eq(r"\mathbf{v}^{n+1}=\mathbf{v}^n+\Delta t\,\mathbf{a}^n",S.TEAL,.75),-.12,-2.07)
            self.play(Write(e),run_time=.8)
            anim(self,img,lambda x:tank(x,track=True),.8,1.45,dur(t,leave=.4))
class S4_DamBreak(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S4_DamBreak"];h=title("Release the column");s=sub("Computed flow • velocity and density")
        img=pic(tank,t=0.);self.add(h,s,img)
        with self.beat(n[0],"The dam-break simulation") as t:
            anim(self,img,lambda x:tank(x,mode="density"),0,1.55,dur(t,leave=1.,cap=11))
            anim(self,img,lambda x:tank(x),1.55,3.4,dur(t,leave=.3,cap=9))
        with self.beat(n[1],"Same particles, continuous field visualization") as t:
            self.play(Transform(h,title("From points to a fluid field")),Transform(s,sub("Smoothed particle occupancy")),run_time=.5)
            anim(self,img,lambda x:tank(3.4,blend=x),0,1,2.)
            anim(self,img,lambda x:tank(x,blend=1.),.4,3.4,dur(t,leave=.5))
        with self.beat(n[2],"Smoothed particle hydrodynamics") as t:
            self.play(Transform(h,title("Local interactions create flow")),Transform(s,sub("2D educational SPH • 3,400 time steps")),run_time=.5)
            anim(self,img,lambda x:tank(x,blend=.65),0,3.4,dur(t,leave=.3,cap=20))
