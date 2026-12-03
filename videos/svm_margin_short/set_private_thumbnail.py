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
    f=ImageFont.truetype(font,size)
    d.text((540,y),s,font=f,fill=c,anchor="mt")
center(240,"SVM",156,"#60a5fa")
center(430,"FIND THE PERFECT",62,"#ffffff")
center(515,"BOUNDARY",105,"#facc15")
for x in range(180,901,60):d.line((x,720,x,1430),fill="#26364a",width=2)
for y in range(720,1431,60):d.line((180,y,900,y),fill="#26364a",width=2)
d.polygon([(355,720),(535,720),(725,1430),(545,1430)],fill="#243b48")
for off in [-90,90]:
    for y in range(720,1410,42):
        x=445+off+(y-720)*190/710
        d.line((x,y,x+7,y+25),fill="#a5b4c6",width=4)
d.line((445,720,635,1430),fill="#ffffff",width=9)
for x,y in [(230,810),(300,960),(260,1100),(360,1240),(420,1350),(425,980),(465,1130)]:
    d.ellipse((x-18,y-18,x+18,y+18),fill="#60a5fa")
for x,y in [(700,800),(810,900),(730,1030),(850,1150),(780,1350),(630,980),(670,1130)]:
    d.ellipse((x-18,y-18,x+18,y+18),fill="#facc15")
center(1530,"VISUAL CURIOSITY",37,"#a5b4c6")
im.save("svm-thumbnail.jpg",quality=93)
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
