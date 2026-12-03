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
    if motif=="audio":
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
