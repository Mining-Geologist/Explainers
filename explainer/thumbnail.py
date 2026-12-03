"""Reusable brand thumbnail renderer. Metadata is data, not executable code."""
import json,sys,math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def make(source,output):
    meta=json.loads(Path(source).read_text())
    spec=meta["thumbnail"]; lines=spec["headline"]
    assert 1<=len(lines)<=3 and all(isinstance(s,str) and 0<len(s)<=32 for s in lines)
    im=Image.new("RGB",(1080,1920),"#07121f");d=ImageDraw.Draw(im)
    cyan="#58dce8";gold="#f7cd59";white="#f4f7fb"
    fonts=Path("/usr/share/fonts/truetype/liberation2")
    def font(size,bold=True):
        p=fonts/("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")
        if not p.exists():p=Path("/usr/share/fonts/truetype/liberation")/p.name
        return ImageFont.truetype(str(p),size)
    def centered(s,y,maxwidth,size,c,bold=True):
        f=font(size,bold)
        while d.textlength(s,font=f)>maxwidth and size>20:
            size-=2;f=font(size,bold)
        d.text((540,y),s,font=f,fill=c,anchor="mm")
    for x in range(0,1081,90):d.line((x,0,x,1920),fill="#102332",width=2)
    for y in range(0,1921,90):d.line((0,y,1080,y),fill="#102332",width=2)
    d.rounded_rectangle((62,70,1018,1850),radius=45,outline="#1d4d59",width=4)
    centered("VISUAL CURIOSITY",155,850,44,cyan)
    for i,s in enumerate(lines):centered(s,355+i*145,920,118,white if i==0 else gold)
    motif=spec.get("motif","chart")
    topic=Path(source).parent.name
    artwork=spec.get("artwork")
    if artwork:
        # Coordinates are normalized to the central artwork area.
        def xy(p):return (150+780*p[0],730+690*p[1])
        palette={"blue":cyan,"gold":gold,"white":white,"muted":"#68818b"}
        for item in artwork:
            c=palette[item["color"]];kind=item["type"]
            if kind=="line":d.line([xy(p) for p in item["points"]],fill=c,width=int(item.get("width",7)))
            elif kind=="dot":
                x,y=xy(item["at"]);r=int(item.get("radius",18));d.ellipse((x-r,y-r,x+r,y+r),fill=c)
            elif kind=="box":
                x,y=xy(item["from"]);xx,yy=xy(item["to"]);d.rounded_rectangle((x,y,xx,yy),radius=12,outline=c,width=6)
            elif kind=="text":
                x,y=xy(item["at"]);d.text((x,y),item["text"],font=font(int(item.get("size",45))),fill=c,anchor="mm")
            else:raise ValueError("Unknown artwork primitive")
    elif topic=="kmeans_clustering_short":
        for cx,cy,col in [(320,900,cyan),(760,930,gold),(530,1250,"#f08cae")]:
            d.ellipse((cx-125,cy-125,cx+125,cy+125),outline=col,width=4)
            for i in range(11):
                a=i*2.4;rr=35+7*i;x=cx+rr*math.cos(a);y=cy+rr*math.sin(a);d.ellipse((x-12,y-12,x+12,y+12),fill=col)
            d.line((cx-25,cy,cx+25,cy),fill=white,width=8);d.line((cx,cy-25,cx,cy+25),fill=white,width=8)
    elif topic=="hundred_prisoners_loop_short":
        for i in range(10):
            a=2*math.pi*i/10;x=540+285*math.cos(a);y=1060+285*math.sin(a)
            b=2*math.pi*(i+1)/10;xx=540+285*math.cos(b);yy=1060+285*math.sin(b)
            d.line((x,y,xx,yy),fill=cyan,width=8)
        for i in range(10):
            a=2*math.pi*i/10;x=540+285*math.cos(a);y=1060+285*math.sin(a)
            d.rounded_rectangle((x-48,y-48,x+48,y+48),radius=12,fill="#163344",outline=gold,width=5);d.text((x,y),str(i+1),font=font(43),fill=white,anchor="mm")
        centered("FOLLOW THE LOOP",1060,420,46,gold)
    elif topic=="eight_balls_two_weighings_short":
        d.line((230,1060,850,990),fill=gold,width=12);d.polygon([(540,1025),(460,1320),(620,1320)],outline=cyan,width=8)
        for cx,cy in [(300,1120),(780,1050)]:
            d.line((cx,cy-100,cx-110,cy+80,cx+110,cy+80,cx,cy-100),fill=cyan,width=5)
            for i in range(3):d.ellipse((cx-85+i*60,cy+15,cx-35+i*60,cy+65),fill=gold if cx==780 and i==1 else white)
        for x in (490,590):d.ellipse((x-28,800,x+28,856),fill=white)
    elif topic=="gradient_boosting_short":
        for i in range(3):
            y=810+i*210;d.rounded_rectangle((180,y,420,y+135),radius=20,outline=cyan,width=6);d.text((300,y+67),f"TREE {i+1}",font=font(40),fill=white,anchor="mm")
            d.line((420,y+67,680,1080),fill=gold,width=7)
        d.ellipse((680,980,880,1180),outline=gold,width=9);d.text((780,1080),"+",font=font(100),fill=gold,anchor="mm")
    elif topic=="random_forest_short":
        for i in range(3):
            x=280+i*260
            for a,b,c,e in [(x,810,x-75,960),(x,810,x+75,960),(x-75,960,x-105,1110),(x-75,960,x-45,1110),(x+75,960,x+45,1110),(x+75,960,x+105,1110)]:d.line((a,b,c,e),fill=cyan,width=7)
            for xx,yy in [(x,810),(x-75,960),(x+75,960),(x-105,1110),(x-45,1110),(x+45,1110),(x+105,1110)]:d.ellipse((xx-19,yy-19,xx+19,yy+19),fill=gold if yy==1110 else cyan)
            d.line((x,1160,540,1320),fill=white,width=5)
        centered("VOTE",1370,600,65,gold)
    elif motif=="audio":
        for cx,col in [(345,cyan),(735,gold)]:
            for r in (210,174,138,96):d.ellipse((cx-r,1030-r,cx+r,1030+r),outline=col,width=5)
            d.ellipse((cx-34,996,cx+34,1064),fill=col)
        for i,col in enumerate((cyan,gold)):
            pts=[(95+j*3,1315+45*i+int(65*math.sin(j*.115+i*.75)*math.sin(j*.018)**2)) for j in range(297)]
            d.line(pts,fill=col,width=7)
    elif motif in ("boosting","chart"):
        d.line([(145,730),(145,1370),(940,1370)],fill="#44606c",width=5)
        pts=[(175,1260),(300,1170),(425,1195),(550,1010),(675,1060),(800,875),(925,770)]
        for x,y in pts:d.ellipse((x-13,y-13,x+13,y+13),fill=gold)
        d.line([(175,1120),(425,1120),(425,1000),(675,1000),(675,825),(925,825)],fill=cyan,width=14)
        for x,y in pts:d.line((x,y,x,1120 if x<425 else 1000 if x<675 else 825),fill="#315363",width=4)
    elif motif in ("forest","network"):
        for j in range(3):
            cx=255+j*285
            for x,y,xx,yy in [(cx,805,cx-72,965),(cx,805,cx+72,965),(cx-72,965,cx-110,1115),(cx-72,965,cx-32,1115),(cx+72,965,cx+32,1115),(cx+72,965,cx+110,1115)]:
                d.line((x,y,xx,yy),fill=cyan,width=7)
            for x,y in [(cx,805),(cx-72,965),(cx+72,965),(cx-110,1115),(cx-32,1115),(cx+32,1115),(cx+110,1115)]:
                d.ellipse((x-20,y-20,x+20,y+20),fill=gold if y==1115 else cyan)
            d.line((cx,1165,540,1320),fill="#68818b",width=5)
        d.ellipse((493,1273,587,1367),fill=gold)
    elif motif in ("geometry","puzzle"):
        for i in range(4):
            for j in range(4):
                x=250+i*147;y=780+j*147
                d.rounded_rectangle((x,y,x+125,y+125),radius=12,outline=cyan if (i+j)%3 else gold,width=8)
    elif motif in ("space","atom"):
        for r in (115,220,310):d.ellipse((540-r,1050-r,540+r,1050+r),outline=cyan,width=5)
        d.ellipse((450,960,630,1140),fill=gold)
        d.ellipse((740,975,800,1035),fill=cyan)
    else:
        for j,col in enumerate((cyan,gold)):
            pts=[(120+i*4,1050+int((145-j*55)*math.sin(i*.045+j*1.3))) for i in range(211)]
            d.line(pts,fill=col,width=10)
    centered(str(spec["subtitle"]),1545,905,49,white,False)
    centered("MATH  •  SCIENCE  •  AI",1740,850,39,cyan)
    im.save(output,"JPEG",quality=92,optimize=True)
if __name__=="__main__":make(sys.argv[1],sys.argv[2])
