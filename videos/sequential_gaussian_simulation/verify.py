"""Verify the encoded stream as well as its frame count and timestamps."""
import sys,json,av,hashlib
from pathlib import Path
from fractions import Fraction
p=Path(sys.argv[1]);src=av.open(str(p))
assert len(src.streams)==1
v=src.streams.video[0]
assert (v.width,v.height,v.average_rate)==(3840,2160,60)
pts=sorted(pkt.pts*v.time_base for pkt in src.demux(v) if pkt.pts is not None)
assert len(pts)==33997 and all(x==Fraction(i,60) for i,x in enumerate(pts))
with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
info=dict(video=p.name,width=v.width,height=v.height,fps=60,seconds=33997/60,frames=len(pts),audio_tracks=0,sha256=sha)
print(info);p.with_suffix('.json').write_text(json.dumps(info,indent=2))
