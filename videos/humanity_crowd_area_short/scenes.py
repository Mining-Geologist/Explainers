"""Original shaded crowd illustrations; scale transforms are continuous.
The large crowds are representative textures, not billions of rendered individuals.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from explainer.short_visuals import *
from explainer.portrait_quality import CheckedPortraitScene
from videos.humanity_crowd_area_short.narration import NARRATION
from videos.humanity_crowd_area_short.model import *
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
def square_compare():
    # Both marks share a linear scale; the square is schematic, not a map.
    side_km=side(PEOPLE)/1000
    width=2.18;cx=-.12;cy=.57
    sq=Square(side_length=width,stroke_color=S.BLUE,stroke_width=2.5,fill_color=S.BLUE,fill_opacity=.18).move_to([cx,cy,0])
    lines=VGroup(*[Line([cx-width/2+i*width/12,cy-width/2,0],[cx-width/2+i*width/12,cy+width/2,0],color=S.BLUE,stroke_width=.6,stroke_opacity=.28) for i in range(1,12)],
                 *[Line([cx-width/2,cy-width/2+i*width/12,0],[cx+width/2,cy-width/2+i*width/12,0],color=S.BLUE,stroke_width=.6,stroke_opacity=.28) for i in range(1,12)])
    area_t=at(label("2,075 km²",34,S.WHITE,width=1.94,weight="BOLD"),cx,cy)
    line=Line([cx-width/2,cy-width/2-.23,0],[cx-width/2+width*MARATHON_KM/side_km,cy-width/2-.23,0],color=S.YELLOW,stroke_width=6)
    race=at(label("Marathon: 42.2 km",23,S.YELLOW,width=3.05),cx,-1.03)
    return VGroup(sq,lines,area_t,line,race)
class S1_Crowd(CheckedPortraitScene):
    def construct(self):
        n=NARRATION["S1_Crowd"];h=title("All humans. One square.")
        s=sub("How much space would we need?",2.42,S.GREY)
        img=view(0);count=card("1 person",-1.86,S.WHITE,40);measure=ruler(1)
        self.add(h,s,img,count,measure)
        def advance(i):
            nonlocal img
            # Match scale through the outgoing illustration shrinking into the
            # incoming crowd, no camera jumps or morphing image pixels.
            new=view(i)
            self.play(FadeIn(new,scale=1.10),FadeOut(img,scale=.30),Transform(count,card(format_n(STAGES[i]),-1.86,S.WHITE if i<5 else S.YELLOW,40)),Transform(measure,ruler(STAGES[i])),run_time=1.0,rate_func=smooth)
            img=new
        with self.beat(n[0],"A 0.5 m × 0.5 m footprint"):
            self.play(Indicate(measure,color=S.TEAL,scale_factor=1.03),run_time=.75)
            self.wait(.65)
        with self.beat(n[1],"Scale the square up"):
            advance(1);self.wait(.35);advance(2)
        with self.beat(n[2],"Each 10× width holds 100× more"):
            self.play(Transform(s,sub("Illustrative crowd blocks",2.42,S.GREY)),run_time=.4)
            advance(3);self.wait(.35);advance(4)
        with self.beat(n[3],"8.3 billion × 0.25 m²"):
            advance(5)
            self.play(Transform(s,sub("Rounded 2026 population estimate",2.42,S.GREY)),run_time=.5)
            self.play(Indicate(count,color=S.YELLOW,scale_factor=1.04),run_time=.65)
        with self.beat(n[4],"Standing room only"):
            comp=square_compare()
            self.play(FadeOut(img),FadeOut(measure),FadeIn(comp),Transform(h,title("Only 45.6 km across")),Transform(s,sub("A square containing all humanity",2.42,S.GREY)),run_time=1.1)
            self.play(Transform(count,card("8.3 billion people",-1.86,S.YELLOW,36)),run_time=.55)
            self.play(Indicate(comp[3],color=S.YELLOW,scale_factor=1.03),run_time=.65)
