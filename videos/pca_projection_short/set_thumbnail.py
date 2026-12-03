from PIL import Image, ImageDraw, ImageFont
import math, os, json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
im=Image.new("RGB",(1080,1920),"#101827")
d=ImageDraw.Draw(im)
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def center(y,s,size,c):
    d.text((540,y),s,font=ImageFont.truetype(font,size),fill=c,anchor="mt")
center(240,"PCA",160,"#60a5fa")
center(435,"LESS DATA",90,"#ffffff")
center(540,"SAME PATTERN",68,"#facc15")
for x in range(180,901,60):d.line((x,720,x,1440),fill="#26364a",width=2)
for y in range(720,1441,60):d.line((180,y,900,y),fill="#26364a",width=2)
u=(.70710678,-.70710678);v=(.70710678,.70710678)
def point(t,s):return (540+t*u[0]+s*v[0],1080+t*u[1]+s*v[1])
d.line((*point(-445,0),*point(445,0)),fill="#facc15",width=9)
for t,s in [(-360,55),(-270,-85),(-180,105),(-75,-65),(45,110),(140,-90),(240,60),(350,-55)]:
    x,y=point(t,s);a,b=point(t,0)
    d.line((x,y,a,b),fill="#93a4b8",width=4)
    angle=math.atan2(b-y,a-x)
    d.polygon([(a,b),(a-18*math.cos(angle-.5),b-18*math.sin(angle-.5)),(a-18*math.cos(angle+.5),b-18*math.sin(angle+.5))],fill="#93a4b8")
    d.ellipse((x-19,y-19,x+19,y+19),fill="#60a5fa")
    d.ellipse((a-11,b-11,a+11,b+11),fill="#facc15")
center(1480,"PROJECT ONTO ONE AXIS",37,"#e2e8f0")
center(1580,"VISUAL CURIOSITY",32,"#a5b4c6")
im.save("pca-thumbnail.jpg",quality=93)
data=json.loads(os.environ.pop("YOUTUBE_TOKEN_JSON"))
data["token_uri"]="https://oauth2.googleapis.com/token"
creds=Credentials.from_authorized_user_info(data)
creds.refresh(Request())
yt=build("youtube","v3",credentials=creds,cache_discovery=False)
v=yt.videos().list(part="snippet,status",id="r5eTERQQLtU").execute()["items"][0]
assert v["snippet"]["channelId"]==data["channel_id"]
assert v["status"]["privacyStatus"]=="public"
assert "Visual Curiosity production ID: pca_projection_short" in v["snippet"]["description"]
yt.thumbnails().set(videoId=v["id"],media_body=MediaFileUpload("pca-thumbnail.jpg",mimetype="image/jpeg")).execute()
print("Thumbnail API accepted; video remains public:",v["id"])
