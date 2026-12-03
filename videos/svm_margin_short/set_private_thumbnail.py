from PIL import Image, ImageDraw, ImageFont
import math, os, json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
im=Image.new("RGB",(1280,720),"#101827")
d=ImageDraw.Draw(im)
font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def txt(x,y,s,size,c):d.text((x,y),s,font=ImageFont.truetype(font,size),fill=c)
for x in range(670,1230,55):d.line((x,90,x,650),fill="#243246",width=1)
for y in range(100,660,55):d.line((670,y,1220,y),fill="#243246",width=1)
d.polygon([(855,95),(980,95),(1130,645),(1005,645)],fill="#263c47")
for off in [-62,62]:
    for y in range(100,635,30):
        x=917+off+(y-95)*150/550
        d.line((x,y,x+5,y+18),fill="#91a5b6",width=3)
d.line((917,95,1067,645),fill="#f8fafc",width=7)
for x,y in [(730,160),(785,255),(740,380),(835,460),(850,575),(898,250),(920,345)]:
    d.ellipse((x-14,y-14,x+14,y+14),fill="#60a5fa")
for x,y in [(1080,150),(1160,210),(1110,330),(1190,420),(1150,570),(1038,300),(1065,400)]:
    d.ellipse((x-14,y-14,x+14,y+14),fill="#facc15")
txt(65,70,"SVM",100,"#60a5fa")
txt(65,245,"FIND THE",69,"#ffffff")
txt(65,330,"PERFECT",83,"#facc15")
txt(65,430,"BOUNDARY",70,"#ffffff")
txt(68,620,"VISUAL CURIOSITY",27,"#a5b4c6")
im.save("svm-thumbnail.jpg",quality=94)
data=json.loads(os.environ.pop("YOUTUBE_TOKEN_JSON"))
data["token_uri"]="https://oauth2.googleapis.com/token"
creds=Credentials.from_authorized_user_info(data)
creds.refresh(Request())
yt=build("youtube","v3",credentials=creds,cache_discovery=False)
v=yt.videos().list(part="snippet,status",id="Yr_SBEFCmrA").execute()["items"][0]
assert v["snippet"]["channelId"]==data["channel_id"]
assert v["status"]["privacyStatus"]=="private"
assert "svm-private-47198114575" in v["snippet"]["description"]
yt.thumbnails().set(videoId=v["id"],media_body=MediaFileUpload("svm-thumbnail.jpg",mimetype="image/jpeg")).execute()
print("Thumbnail API accepted; video remains private:",v["id"])
