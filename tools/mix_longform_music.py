"""Mix a licensed music bed into a finished MP4; never execute topic code."""
import argparse, hashlib, json, math, subprocess
from pathlib import Path

def probe(p):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)]))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,required=True)
    ap.add_argument("--assets",type=Path,required=True)
    ap.add_argument("--catalog",type=Path,required=True)
    ap.add_argument("--track",default="auto")
    ap.add_argument("--topic",required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    catalog=json.loads(args.catalog.read_text())
    if args.track=="auto":
        # Stable selection per topic; explicit override supported.
        idx=int(hashlib.sha256(args.topic.encode()).hexdigest()[:8],16)%len(catalog)
        track=catalog[idx]
    else:
        track=next(x for x in catalog if x["id"]==args.track)
    music=args.assets/track["file"]
    if sha(music)!=track["sha256"]:
        raise SystemExit("Music file differs from supplied approved asset.")
    info=probe(args.input)
    video=next(s for s in info["streams"] if s["codec_type"]=="video")
    if not any(s["codec_type"]=="audio" for s in info["streams"]):
        raise SystemExit("Missing narration")
    duration=float(video.get("duration",info["format"]["duration"]))
    if not math.isfinite(duration) or not 180<duration<=1500:
        raise SystemExit("Invalid long-form duration")
    fade=min(1.5,duration/3)
    # Normalize the bed independently, reduce it by another 9 dB, and duck
    # against speech. Keep narration at unity; copy video stream unchanged.
    graph=(
      "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voice][key];"
      f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={duration},"
      "asetpts=PTS-STARTPTS,loudnorm=I=-24:TP=-3:LRA=7,aresample=48000,volume=-9dB,"
      f"afade=t=in:st=0:d={fade},afade=t=out:st={duration-fade}:d={fade}[bed];"
      "[bed][key]sidechaincompress=threshold=0.025:ratio=5:attack=15:release=300[ducked];"
      "[voice][ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:level=false[mix]"
    )
    args.output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(args.input),
      "-stream_loop","-1","-i",str(music),"-filter_complex",graph,
      "-map","0:v:0","-map","[mix]","-c:v","copy","-c:a","aac","-b:a","192k",
      "-t",str(duration),"-movflags","+faststart",str(args.output)],check=True)
    result=probe(args.output)
    if abs(float(result["format"]["duration"])-duration)>.25:
        raise SystemExit("Mixed duration differs from original")
    if not any(s["codec_type"]=="audio" for s in result["streams"]):
        raise SystemExit("Mixed audio missing")
    report={"track":track["id"],"title":track["title"],"artist":track["artist"],
       "attribution":track["attribution"],"duration_seconds":duration,
       "license_status":track["license_status"]}
    args.output.with_suffix(".music.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Music mixed:",track["title"],"—",track["artist"])

if __name__=="__main__":main()
