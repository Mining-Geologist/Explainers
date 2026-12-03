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
    # Two stylized audio records, overlapping waveforms and matching vector directions.
    for cx,col in [(345,cyan),(735,gold)]:
        for r in (210,174,138,96):d.ellipse((cx-r,1030-r,cx+r,1030+r),outline=col,width=5)
        d.ellipse((cx-34,996,cx+34,1064),fill=col)
    for i,col in enumerate((cyan,gold)):
        pts=[(95+j*3,1315+45*i+int(65*math.sin(j*.115+i*.75)*math.sin(j*.018)**2)) for j in range(297)]
        d.line(pts,fill=col,width=7)
    centered(str(spec["subtitle"]),1545,905,49,white,False)
    centered("MATH  •  SCIENCE  •  AI",1740,850,39,cyan)
    im.save(output,"JPEG",quality=92,optimize=True)
if __name__=="__main__":make(sys.argv[1],sys.argv[2])
