import json,os,tempfile
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from explainer.thumbnail import make
data=json.loads(os.environ.pop("YOUTUBE_TOKEN_JSON"));data["token_uri"]="https://oauth2.googleapis.com/token"
creds=Credentials.from_authorized_user_info(data);creds.refresh(Request())
yt=build("youtube","v3",credentials=creds,cache_discovery=False)
ch,=yt.channels().list(part="snippet,contentDetails",mine=True).execute()["items"]
assert ch["id"]==data["channel_id"] and ch["snippet"]["customUrl"].lower().lstrip("@")=="thevisualcuriosity"
topics={"kmeans_clustering_short","hundred_prisoners_loop_short","eight_balls_two_weighings_short","gradient_boosting_short","random_forest_short"}
seen=set();page=None;skipped=[]
while True:
    args=dict(part="contentDetails",playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"],maxResults=50)
    if page:args["pageToken"]=page
    res=yt.playlistItems().list(**args).execute()
    ids=[i["contentDetails"]["videoId"] for i in res["items"]]
    if ids:
        for v in yt.videos().list(part="snippet,status",id=",".join(ids)).execute()["items"]:
            desc=v["snippet"]["description"]
            topic=next((t for t in topics if "Visual Curiosity production ID: "+t in desc.splitlines()),None)
            if not topic:
                skipped.append(v["snippet"]["title"]);continue
            assert topic not in seen,"Duplicate production marker"
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)/"thumbnail.jpg";make(Path("videos")/topic/"metadata.json",out)
                yt.thumbnails().set(videoId=v["id"],media_body=MediaFileUpload(str(out),mimetype="image/jpeg")).execute()
            seen.add(topic);print("Updated",topic,v["id"],v["status"]["privacyStatus"],flush=True)
    page=res.get("nextPageToken")
    if not page:break
print("Not targeted (including PCA/SVM already handled):",skipped)
print("Missing target topics:",sorted(topics-seen))
