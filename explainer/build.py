"""Render every scene (with narration) and stitch the final video.

    .venv/bin/python -m explainer.build muon                  # 720p, kokoro voice
    .venv/bin/python -m explainer.build muon -q h             # 1080p60
    .venv/bin/python -m explainer.build shampoo --tts silent  # fast, no audio
    .venv/bin/python -m explainer.build muon --only S4_SVD    # one scene

Each video lives in videos/<name>/ with narration.py (NARRATION, SCENE_ORDER)
and scenes.py. Renders go to media/<name>/ so videos never overwrite each other.

Scenes render one at a time: Manim's shared LaTeX cache races when scenes
render in parallel.
"""
import argparse
import importlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
QUALITY_DIR = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}


def render(video: str, scene: str, q: str, env: dict) -> Path:
    media = ROOT / "media" / video
    cmd = [str(ROOT / ".venv/bin/manim"), f"-q{q}", "--media_dir", str(media),
           str(ROOT / "videos" / video / "scenes.py"), scene]
    r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if line.startswith("[layout]") or line.startswith("  OVERLAP") or line.startswith("  OFF-FRAME"):
            print("   ", line)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        raise SystemExit(f"render failed: {scene}")
    return media / "videos/scenes" / QUALITY_DIR[q] / f"{scene}.mp4"


def duration(p: Path) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(p)], text=True)
    return float(out.strip())


def _has_audio(p: Path) -> bool:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a",
                                   "-show_entries", "stream=index", "-of", "csv=p=0", str(p)], text=True)
    return bool(out.strip())


def _ts(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


def _parse_ts(s: str) -> float:
    h, m, rest = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))


def merge_srt(parts: list[tuple[Path, float]], out: Path):
    blocks, n = [], 0
    for srt, offset in parts:
        if not srt.exists():
            continue
        for block in srt.read_text().strip().split("\n\n"):
            lines = block.splitlines()
            m = re.match(r"(\S+) --> (\S+)", lines[1]) if len(lines) > 2 else None
            if not m:
                continue
            n += 1
            a, b = (_parse_ts(x) + offset for x in m.groups())
            blocks.append(f"{n}\n{_ts(a)} --> {_ts(b)}\n" + "\n".join(lines[2:]))
    out.write_text("\n\n".join(blocks) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", help="folder name under videos/, e.g. muon")
    ap.add_argument("-q", default="m", choices=list(QUALITY_DIR))
    ap.add_argument("--tts", default="kokoro")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()

    env = {**os.environ, "EXPLAINER_TTS": args.tts}
    order = importlib.import_module(f"videos.{args.video}.narration").SCENE_ORDER
    scenes = args.only or order
    clips = []
    for s in scenes:
        print(f"→ {s}", flush=True)
        clips.append(render(args.video, s, args.q, env))
    if args.only:
        return

    out_dir = ROOT / "videos" / args.video / "output"
    out_dir.mkdir(exist_ok=True)
    # Pad each clip's audio with silence to exactly its video length, otherwise
    # the shortfalls accumulate across clips and narration drifts out of sync.
    padded = []
    for c in clips:
        p = out_dir / f"padded_{c.name}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(c), "-f", "lavfi",
                        "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
                        "[0:a]aresample=48000,aformat=channel_layouts=stereo,apad[a]" if _has_audio(c)
                        else "[1:a]anull[a]",
                        "-map", "0:v", "-map", "[a]", "-t", f"{duration(c):.3f}",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(p)], check=True)
        padded.append(p)
    lst = out_dir / "concat.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in padded))
    final = out_dir / f"{args.video}_{QUALITY_DIR[args.q]}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(final)], check=True)
    for p in padded:
        p.unlink()

    offsets, t = [], 0.0
    for c in clips:
        offsets.append((c.with_suffix(".srt"), t))
        t += duration(c)
    merge_srt(offsets, final.with_suffix(".srt"))
    print(f"\n✓ {final}  ({t / 60:.1f} min)\n✓ {final.with_suffix('.srt')}")


if __name__ == "__main__":
    main()
