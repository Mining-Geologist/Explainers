"""Original procedural shaded cloud and water droplets, plus geometric scale illustration."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.cloud_weight_quiz_short.narration import NARRATION
from videos.cloud_weight_quiz_short.model import *
from PIL import Image, ImageFilter
from functools import lru_cache

@lru_cache(maxsize=1)
def cloud_pixels():
    # A soft, lit envelope of overlapping 3D lobes. Orthographic projection.
    w,h=840,520
    yy,xx=np.mgrid[:h,:w].astype(np.float32)
    lobes=[(170,330,104,10),(260,325,137,24),(380,323,151,36),
           (520,324,143,18),(655,335,107,10),(270,237,111,18),
           (388,180,145,4),(510,228,128,18),(605,267,95,30),
           (331,300,101,105),(461,286,110,100),(559,337,88,94),
           (215,348,75,65),(405,367,80,98)]
    depth=np.full((h,w),-1000.,np.float32)
    edge=np.full((h,w),-1000.,np.float32)
    for cx,cy,r,z in lobes:
        d2=(xx-cx)**2+(yy-cy)**2
        inside=d2<=r*r
        front=z+np.sqrt(np.maximum(0,r*r-d2))
        depth=np.maximum(depth,np.where(inside,front,-1000))
        edge=np.maximum(edge,r-np.sqrt(d2))
    alpha=np.clip((edge+3)/6,0,1)
    # Smooth the lobe joins and use depth gradients for directional lighting.
    norm=np.clip((depth+100)/350,0,1)
    soft=np.asarray(Image.fromarray((norm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)),dtype=float)/255
    gy,gx=np.gradient(soft)
    diffuse=np.clip(.76-12*gx-14*gy, .32,1)
    vertical=np.clip(1-yy/h,.1,1)
    lum=np.clip(.54+.30*diffuse+.24*vertical+.11*soft,0,1)
    rgb=np.stack([100+155*lum,128+127*lum,165+90*lum],axis=-1)
    return np.dstack([rgb,alpha*255]).astype(np.uint8)
def cloud(w=3.35,y=1.1):
    return ImageMobject(cloud_pixels()).scale_to_fit_width(w).move_to([-.12,y,0])

def option(letter,txt,y):
    r=at(RoundedRectangle(width=3.15,height=.50,corner_radius=.09,stroke_color=S.DIM,stroke_width=1.4,fill_color="#182431",fill_opacity=1),-.12,y)
    a=at(label(letter,25,S.YELLOW,width=.35,weight="BOLD"),-1.35,y)
    t=at(label(txt,28,S.WHITE,width=2.05,weight="BOLD"),-.04,y)
    return VGroup(r,a,t)

def cube(size=1.0,center=(-.12,.55),col=S.BLUE,opacity=.09):
    # Oblique projection of equal-length cube edges; schematic, not perspective.
    x,y=center
    a=np.array([x-size*.50,y-size*.47,0])
    b=a+np.array([size*.81,0,0]);c=b+np.array([size*.34,size*.25,0]);d=a+np.array([size*.34,size*.25,0])
    up=np.array([0,size*.81,0]);e,f,g,h=[p+up for p in (a,b,c,d)]
    faces=VGroup(Polygon(a,b,f,e,stroke_width=0,fill_color=col,fill_opacity=opacity),
                 Polygon(b,c,g,f,stroke_width=0,fill_color=col,fill_opacity=opacity*.65),
                 Polygon(e,f,g,h,stroke_width=0,fill_color=col,fill_opacity=opacity*1.7))
    edges=VGroup(*[Line(p,q,color=col,stroke_width=2,stroke_opacity=.85) for p,q in [(a,b),(b,c),(c,g),(g,h),(h,e),(e,a),(b,f),(f,g),(e,f)]],
                 *[DashedLine(p,q,color=col,stroke_width=1.2,stroke_opacity=.4,dash_length=.06) for p,q in [(a,d),(d,c),(d,h)]])
    return VGroup(faces,edges)

@lru_cache(maxsize=1)
def droplet_pixels():
    d=160;yy,xx=np.mgrid[:d,:d];x=(xx-79.5)/76;y=-(yy-79.5)/76
    rr=x*x+y*y;z=np.sqrt(np.maximum(0,1-rr))
    light=np.clip(-.4*x+.5*y+.77*z,0,1)
    spec=np.maximum(0,-.34*x+.43*y+.84*z)**25
    lum=.28+.72*light
    rgb=np.clip(lum[:,:,None]*np.array([76,187,245])+spec[:,:,None]*np.array([100,90,65]),0,255)
    alpha=np.clip((1-np.sqrt(rr))*76+.5,0,1)*255
    return np.dstack([rgb,alpha]).astype(np.uint8)
def droplets():
    rng=np.random.default_rng(18)
    # Representative droplets; their number and sizes are deliberately not to scale.
    out=Group()
    for x,y,r in zip(rng.uniform(-1.13,.92,25),rng.uniform(-.30,1.50,25),rng.uniform(.07,.16,25)):
        out.add(ImageMobject(droplet_pixels()).scale_to_fit_width(r).move_to([x,y,0]))
    return out

def elephant():
    # Small original silhouette, with a lighter ear and a curved trunk.
    col="#8FAFC3";dark="#526C83"
    body=Ellipse(width=.22,height=.135,stroke_width=0,fill_color=col,fill_opacity=1).move_to([-.035,.015,0])
    legs=VGroup(*[RoundedRectangle(width=.034,height=.085,corner_radius=.009,stroke_width=0,fill_color=dark,fill_opacity=1).move_to([x,-.062,0]) for x in (-.10,-.035,.027)])
    head=Circle(radius=.064,stroke_width=0,fill_color=col,fill_opacity=1).move_to([.087,.036,0])
    ear=Ellipse(width=.069,height=.104,stroke_width=0,fill_color="#B3C9D6",fill_opacity=1).move_to([.045,.027,0])
    trunk=VMobject(color=col,stroke_width=3.1).set_points_smoothly([[.127,.019,0],[.142,-.045,0],[.167,-.071,0],[.185,-.039,0]])
    return VGroup(legs,body,head,ear,trunk)
def herd():
    icon=elephant()
    return VGroup(*[icon.copy().move_to([-.12+(c-4.5)*.295,.40+(4.5-r)*.185,0]) for r in range(10) for c in range(10)])

class S1_Cloud(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Cloud"]
        h=title("How heavy is this cloud?")
        s=sub("Guess the mass of its water",2.42,S.GREY)
        c=cloud(3.38,1.25)
        opts=VGroup(option("A","5 tonnes",-.08),option("B","50 tonnes",-.76),option("C","500 tonnes",-1.44))
        timer=at(Rectangle(width=2.95,height=.075,stroke_width=0,fill_color=S.YELLOW,fill_opacity=1),-.12,-2.03)
        self.add(h,s)
        with self.beat(n[0],"Pick A, B or C"):
            self.play(FadeIn(c,shift=UP*.08),run_time=.65)
            self.play(LaggedStart(*[FadeIn(o,shift=UP*.08) for o in opts],lag_ratio=.22),run_time=1.0)
            self.play(FadeIn(timer),run_time=.25)
            self.play(timer.animate.stretch_to_fit_width(.02).align_to(timer,LEFT),run_time=1.9,rate_func=linear)
        unit=cube(2.35,(-.12,.64))
        drop=droplets()
        density=card("0.5 g per m³",-1.55,S.TEAL,36)
        with self.beat(n[1],"A tiny amount of liquid water"):
            self.play(FadeOut(opts),FadeOut(timer),FadeOut(c,scale=1.15),Transform(h,title("Zoom inside the cloud")),Transform(s,sub("One cubic metre",2.42,S.GREY)),FadeIn(unit),run_time=.85)
            self.play(LaggedStart(*[FadeIn(d,scale=.65) for d in drop],lag_ratio=.025),run_time=1.0)
            self.play(FadeIn(density),run_time=.5)
        big=cube(2.55,(-.12,.60),S.BLUE,.035)
        inside=cloud(2.55,.62)
        length=at(label("1 km × 1 km × 1 km",25,S.TEAL,width=3.1),-.12,-1.02)
        vol=card("1,000,000,000 m³",-1.70,S.WHITE,31)
        with self.beat(n[2],"A billion tiny amounts add up"):
            self.play(FadeOut(drop),FadeOut(density),Transform(unit,big),FadeIn(inside,scale=.65),Transform(h,title("Now zoom back out")),Transform(s,sub("Approximate cloud volume",2.42,S.GREY)),run_time=1.0)
            self.play(FadeIn(length),FadeIn(vol),run_time=.6)
            self.play(Indicate(vol,color=S.YELLOW,scale_factor=1.025),run_time=.5)
        animals=herd()
        mass=card(f"{TONNES:,.0f} tonnes",-1.54,S.YELLOW,40)
        compare=at(label("100 elephants × 5 tonnes",24,S.GREY,width=3.15),-.12,-2.12)
        with self.beat(n[3],"The answer is C"):
            self.play(FadeOut(unit),FadeOut(inside),FadeOut(length),FadeOut(vol),Transform(h,title("That is 500 tonnes!")),Transform(s,sub("Liquid water alone",2.42,S.GREY)),run_time=.65)
            self.play(LaggedStart(*[FadeIn(a,scale=.8) for a in animals],lag_ratio=.014),run_time=1.35)
            self.play(FadeIn(mass),FadeIn(compare),run_time=.6)
        floating=cloud(3.10,1.02)
        arrows=VGroup(*[Arrow([x,-.93,0],[x,.04,0],buff=0,color=S.TEAL,stroke_width=4,max_tip_length_to_length_ratio=.22) for x in (-1.12,-.45,.22,.89)])
        rain=VGroup(*[Line([x,.12,0],[x-.06,-.30,0],stroke_width=3,color=S.BLUE) for x in (-.85,-.35,.15,.65)])
        explanation=at(label("Rising air",30,S.TEAL,weight="BOLD"),-.12,-1.53)
        with self.beat(n[4],"Tiny droplets fall slowly"):
            self.play(FadeOut(animals),FadeOut(mass),FadeOut(compare),Transform(h,title("Why doesn't it fall?")),Transform(s,sub("Microscopic droplets",2.42,S.GREY)),FadeIn(floating),run_time=.75)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows],lag_ratio=.15),FadeIn(explanation),run_time=1.1)
            self.play(FadeOut(arrows),Transform(explanation,at(label("Larger drops fall as rain",28,S.BLUE,width=3.15,weight="BOLD"),-.12,-1.53)),run_time=.5)
            self.play(LaggedStart(*[FadeIn(r,shift=DOWN*.35) for r in rain],lag_ratio=.14),run_time=.8)
            self.play(rain.animate.shift(DOWN*.45),run_time=.65)
