"""Original shaded crowd illustrations; scale transforms are continuous.
The large crowds are representative textures, not billions of rendered individuals.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.humanity_crowd_quiz_short.narration import NARRATION
from videos.humanity_crowd_quiz_short.model import *
from PIL import Image,ImageDraw,ImageFilter
from functools import lru_cache
import math

W=1000
H=1040
SKIN=[(193,126,86),(234,180,132),(116,77,60),(218,155,105)]
SHIRT=[(68,163,187),(76,121,173),(213,157,83),(116,168,151),(165,131,178)]
def shade(c,k):return tuple(int(max(0,min(255,v*k))) for v in c)
@lru_cache(maxsize=32)
def person(index):
    # Supersampled original human figurine: shaded head, torso, limbs and soft shadow.
    im=Image.new("RGBA",(160,260),(0,0,0,0));d=ImageDraw.Draw(im)
    skin=SKIN[index%len(SKIN)];shirt=SHIRT[(index*3)%len(SHIRT)]
    d.ellipse((20,224,144,250),fill=(0,0,0,85))
    def pill(box,c,r=12):
        d.rounded_rectangle(box,radius=r,fill=shade(c,.70))
        x,y,x1,y1=box
        d.rounded_rectangle((x+3,y+2,x1-4,y1-3),radius=max(2,r-3),fill=c)
    pill((48,155,77,230),(51,74,96),10)
    pill((83,155,112,230),(46,65,83),10)
    pill((43,220,78,234),(42,48,59),6)
    pill((81,220,116,234),(42,48,59),6)
    pill((24,86,50,153),skin,12);pill((110,86,136,153),skin,12)
    pill((40,68,120,163),shirt,24)
    d.rounded_rectangle((48,75,69,145),radius=10,fill=shade(shirt,1.18))
    pill((67,53,94,76),shade(skin,.88),8)
    # Gradient concentric elliptical head, not a flat stick figure.
    d.ellipse((49,9,111,74),fill=shade(skin,.64))
    for i in range(23):
        a=i/22
        x0=51+i*.55;y0=11+i*.50;x1=108-i*.72;y1=71-i*.79
        d.ellipse((x0,y0,x1,y1),fill=shade(skin,.83+.26*a))
    d.arc((54,10,107,44),185,345,fill=(54,42,38),width=7)
    return im

def tile_canvas(n,kind):
    im=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    # Orthographic oblique square: x,y span equal distances in world space.
    ox,oy=500,665
    vx=(365,-120);vy=(-365,-120)
    def pos(u,v):return (ox+u*vx[0]+v*vy[0],oy+u*vx[1]+v*vy[1])
    corners=[pos(0,0),pos(1,0),pos(1,1),pos(0,1)]
    d.polygon([(x,y+17) for x,y in corners],fill=(21,42,56,255))
    d.polygon(corners,fill=(27,54,68,255),outline=(104,174,196,255),width=3)
    if n==1:
        pic=person(0).resize((230,374),Image.Resampling.LANCZOS)
        x,y=pos(.5,.5);im.alpha_composite(pic,(round(x-115),round(y-352)))
    else:
        # At large scales, each glyph is explicitly a representative block.
        w=max(8,round(650/n));hh=round(w*1.625)
        sprites=[person(i).resize((w,hh),Image.Resampling.LANCZOS) for i in range(20)]
        for j,i in sorted([(j,i) for j in range(n) for i in range(n)],key=lambda ij:-(ij[0]+ij[1])):
            x,y=pos((i+.5)/n,(j+.5)/n)
            im.alpha_composite(sprites[(i*7+j*11)%20],(round(x-w/2),round(y-hh*.90)))
    return np.array(im)

@lru_cache(maxsize=8)
def image_stage(i):
    return tile_canvas([1,10,24,32,42,52][i],i)

def view(i):
    return ImageMobject(image_stage(i)).scale_to_fit_width(3.74).move_to([-.12,.48,0])

def format_n(n):
    return {1:"1 person",100:"100 people",10000:"10,000 people",1000000:"1 million",100000000:"100 million",PEOPLE:"8.3 billion"}[n]
def size_text(n):
    s=side(n)
    return f"{s:g} m per side" if s<1000 else f"{s/1000:.1f} km per side"

def ruler(n):
    # Fixed-width illustration of the square's true side measurement at each scale.
    y=-.88;left=-1.36;right=1.12
    l=Line([left,y,0],[right,y,0],color=S.TEAL,stroke_width=2)
    ticks=VGroup(*[Line([x,y-.07,0],[x,y+.07,0],color=S.TEAL,stroke_width=2) for x in (left,right)])
    t=at(label(size_text(n),25,S.TEAL,width=3.1),-.12,-1.15)
    return VGroup(l,ticks,t)

# Original illustrative skyline/landmark icons, not geographic outlines.
def skyline(kind):
    color=[S.BLUE,S.TEAL,S.PURPLE][kind]
    if kind==0:
        heights=[.21,.40,.29,.58,.36,.25]
        b=VGroup(*[Rectangle(width=.088,height=h,stroke_width=0,fill_color=color,fill_opacity=.85).move_to([-.28+i*.112,h/2,0]) for i,h in enumerate(heights)])
        b.add(Line([.056,.58,0],[.056,.73,0],color=color,stroke_width=2))
    elif kind==1:
        b=VGroup(*[Rectangle(width=.12,height=h,stroke_width=0,fill_color=color,fill_opacity=.85).move_to([-.27+i*.15,h/2,0]) for i,h in enumerate([.27,.43,.32])])
        b.add(Line([.23,0,0],[.19,.48,0],color=S.YELLOW,stroke_width=3))
        for dx,dy in [(-.14,.03),(.14,.03),(-.08,.13),(.10,.11)]:
            b.add(Line([.19,.48,0],[.19+dx,.48+dy,0],color=S.TEAL,stroke_width=3))
    else:
        b=VGroup(Rectangle(width=.31,height=.24,stroke_width=0,fill_color=color,fill_opacity=.7).move_to([0,.12,0]),
                 Rectangle(width=.14,height=.36,stroke_width=0,fill_color=color,fill_opacity=.95).move_to([0,.42,0]),
                 Triangle(stroke_width=0,fill_color=color,fill_opacity=1).scale(.12).move_to([0,.67,0]),
                 Rectangle(width=.045,height=.085,stroke_width=0,fill_color=S.YELLOW,fill_opacity=1).move_to([0,.52,0]))
        for j in range(3):
            b.add(Line([-.33+j*.035,-.04,0],[.33-j*.035,-.04-j*.045,0],color=S.BLUE,stroke_width=1.8))
    return b.scale_to_fit_height(.54)
def option(i,name,y):
    bg=at(RoundedRectangle(width=3.30,height=.80,corner_radius=.12,stroke_color=S.DIM,stroke_width=1.6,fill_color="#19232F",fill_opacity=1),-.12,y)
    a=at(label("ABC"[i],28,S.YELLOW,width=.35,weight="BOLD"),-1.39,y)
    icon=skyline(i).move_to([1.11,y-.02,0])
    t=at(label(name,30,S.WHITE,width=1.88,weight="BOLD"),-.18,y)
    return VGroup(bg,a,t,icon)
def land_tile(place,value,y,col):
    # A bar with true relative linear area (Rhode Island = full width).
    t=at(label(place,25,S.WHITE,width=1.6),-.90,y+.19)
    v=at(label(f"{value:,.0f} km²",24,col,width=1.38),.82,y+.19)
    bg=at(Rectangle(width=3.05,height=.17,stroke_width=0,fill_color=S.DIM,fill_opacity=1),-.12,y-.18)
    fill=Rectangle(width=max(.012,3.05*value/RHODE_ISLAND),height=.17,stroke_width=0,fill_color=col,fill_opacity=1).align_to(bg,LEFT).match_y(bg)
    return VGroup(t,v,bg,fill)
def tokyo_comparison():
    # Same scale, areas represented by squares; no claim of a literal map fit.
    w=2.52;cx=-.12;cy=.45
    outer=Square(side_length=w,stroke_color=S.TEAL,stroke_width=2.7,fill_color=S.TEAL,fill_opacity=.18).move_to([cx,cy,0])
    inner=Square(side_length=w*sqrt(NEED/TOKYO),stroke_color=S.YELLOW,stroke_width=2.7,fill_color=S.YELLOW,fill_opacity=.17).move_to([cx,cy,0])
    dots=VGroup(*[Dot([cx+(i-5.5)*.186,cy+(j-5.5)*.186,0],radius=.026,color=S.BLUE) for i in range(12) for j in range(12)])
    return VGroup(outer,inner,dots)
def ny_tiles():
    # Exactly 58 whole crowd-area units plus fractional remaining land area.
    tiles=VGroup()
    cell=.295
    for i in range(int(NY_RATIO)+1):
        r,c=divmod(i,8);x=-1.26+c*.325;y=1.40-r*.325
        bg=at(Square(side_length=cell,stroke_color=S.DIM,stroke_width=1,fill_color="#182B38",fill_opacity=1),x,y)
        frac=min(1,NY_RATIO-i)
        fg=Rectangle(width=cell*frac,height=cell,stroke_width=0,fill_color=S.YELLOW if i==0 else S.BLUE,fill_opacity=.9).align_to(bg,LEFT).match_y(bg)
        tiles.add(VGroup(bg,fg))
    return tiles
class S1_Quiz(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Quiz"];h=title("Where would we all fit?")
        s=sub("8.3 billion people",2.42,S.GREY)
        self.add(h,s)
        opts=VGroup(option(0,"Manhattan",1.43),option(1,"Miami",.43),option(2,"Rhode Island",-.57))
        prompt=at(label("Pick A, B or C",30,S.YELLOW,weight="BOLD"),-.12,-1.57)
        timer=at(RoundedRectangle(width=2.9,height=.09,corner_radius=.035,stroke_width=0,fill_color=S.YELLOW,fill_opacity=1),-.12,-2.10)
        with self.beat(n[0],"Make your guess"):
            self.play(LaggedStart(*[FadeIn(o,shift=UP*.12) for o in opts],lag_ratio=.20),run_time=1.2)
            self.play(FadeIn(prompt),FadeIn(timer),run_time=.45)
            self.play(timer.animate.stretch_to_fit_width(.03).align_to(timer,LEFT),run_time=2.4,rate_func=linear)
        img=view(0);count=card("1 person",-1.86,S.WHITE,38);measure=ruler(1)
        def advance(i):
            nonlocal img
            new=view(i)
            self.play(FadeOut(img,scale=.40),FadeIn(new,scale=1.06),Transform(count,card(format_n(STAGES[i]),-1.86,S.YELLOW if i==5 else S.WHITE,38)),Transform(measure,ruler(STAGES[i])),run_time=.92,rate_func=smooth)
            img=new
        with self.beat(n[1],"A very tight standing footprint"):
            self.play(FadeOut(opts),FadeOut(prompt),FadeOut(timer),Transform(h,title("Start with one person")),Transform(s,sub("0.5 m × 0.5 m",2.42,S.GREY)),FadeIn(img),FadeIn(count),FadeIn(measure),run_time=.85)
            advance(1);advance(2);advance(3)
        with self.beat(n[2],"How much land is that?"):
            self.play(Transform(s,sub("Illustrative crowd blocks",2.42,S.GREY)),run_time=.35)
            advance(4);advance(5)
            self.play(Transform(h,title("2,075 km²")),Transform(s,sub("45.6 km on each side",2.42,S.TEAL)),run_time=.65)
            self.wait(.4)
        with self.beat(n[3],"The answer is C"):
            bars=VGroup(land_tile("Manhattan",MANHATTAN,1.48,S.RED),land_tile("Miami",MIAMI,.67,S.RED),land_tile("Crowd needed",NEED,-.14,S.YELLOW),land_tile("Rhode Island",RHODE_ISLAND,-.95,S.GREEN))
            self.play(FadeOut(img),FadeOut(count),FadeOut(measure),Transform(h,title("Which place is big enough?")),Transform(s,sub("Land area comparison",2.42,S.GREY)),run_time=.6)
            for i in range(4):
                self.play(FadeIn(bars[i],shift=UP*.10),run_time=.38)
            answer=card("C. Rhode Island",-1.93,S.GREEN,34)
            self.play(FadeIn(answer),run_time=.48)
            self.wait(.35)
        with self.beat(n[4],"Standing room only"):
            tok=tokyo_comparison()
            top=at(label("Tokyo: 2,200 km²",28,S.TEAL,width=3.18),-.12,-1.27)
            bottom=at(label("All humans: 2,075 km²",28,S.YELLOW,width=3.18),-.12,-1.86)
            self.play(FadeOut(bars),FadeOut(answer),FadeIn(tok),FadeIn(top),FadeIn(bottom),Transform(h,title("But look at Tokyo...")),Transform(s,sub("Metropolis • area comparison",2.42,S.GREY)),run_time=.85)
            self.wait(1.15)
            tiles=ny_tiles()
            legend=at(label("1 tile = all humanity",26,S.GREY,width=3.1),-.12,-1.36)
            mult=card("58.8× the crowd area",-1.99,S.YELLOW,35)
            self.play(FadeOut(tok),FadeOut(top),FadeOut(bottom),Transform(h,title("New York State")),Transform(s,sub("Land area only",2.42,S.GREY)),run_time=.65)
            self.play(LaggedStart(*[FadeIn(t,scale=.85) for t in tiles],lag_ratio=.032),FadeIn(legend),run_time=1.35)
            self.play(FadeIn(mult,scale=.9),run_time=.65)
            self.wait(.4)
