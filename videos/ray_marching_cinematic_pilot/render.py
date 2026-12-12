"""Render only trusted benchmark code; no network, keys or uploads."""
import argparse,json,time
from pathlib import Path
import numpy as np
from PIL import Image
import av
from program import frame,DURATION,PTS,LENS
p=argparse.ArgumentParser();p.add_argument("--width",type=int,default=720);p.add_argument("--fps",type=int,default=30);p.add_argument("--out",type=Path,default=Path("output"));p.add_argument("--stills-only",action="store_true");a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True);h=a.width*16//9;assert a.width%2==h%2==0
start=time.monotonic()
for t in (2,8,12,18,24,30,37,43,48,53,60,69):
    im=frame(t,a.width,h);assert im.shape==(h,a.width,3) and im.dtype==np.uint8
    Image.fromarray(im).save(a.out/f"preview-{t:02d}.jpg",quality=92)
if not a.stills_only:
    with av.open(str(a.out/"Ray_Marching_Cinematic_Pilot.mp4"),"w") as out:
        s=out.add_stream("libx264",rate=a.fps);s.width=a.width;s.height=h;s.pix_fmt="yuv420p";s.options={"preset":"veryfast","crf":"17","threads":"2"}
        for i in range(round(DURATION*a.fps)):
            f=av.VideoFrame.from_ndarray(frame(i/a.fps,a.width,h),format="rgb24");f.pts=i
            for pkt in s.encode(f):out.mux(pkt)
            if i%240==0:print("render",i,round(time.monotonic()-start,1),flush=True)
        for pkt in s.encode():out.mux(pkt)
(a.out/"metrics.json").write_text(json.dumps({"duration":DURATION,"width":a.width,"height":h,"fps":a.fps,"ray_step_distances":LENS.tolist(),"ray_positions":PTS.tolist(),"elapsed_seconds":time.monotonic()-start},indent=2))
