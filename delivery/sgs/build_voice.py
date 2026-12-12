"""Reassemble the exact stereo MP4 from the verified picture and interleaved audio/container bytes."""
from pathlib import Path
import hashlib, struct, av
def digest(file):
    with open(file,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
picture=Path('picture/SGS-picture-4K60.mp4')
assert digest(picture)=='6020a1095bf6cab99ea11dddd9acb769ec7ec9149f3c2e39a34daa798957e1cf'
target=Path('SGS-Narrated-4K60.mp4')
with av.open(str(picture)) as original, open('sgs-video.patch','rb') as extra, target.open('wb') as result:
    for video in original.demux(video=0):
        if not video.size: continue
        length,size=struct.unpack('>II',extra.read(8))
        assert size==video.size
        result.write(extra.read(length))
        result.write(bytes(video))
    length,size=struct.unpack('>II',extra.read(8))
    assert size==0
    result.write(extra.read(length))
    assert not extra.read()
assert digest(target)=='fc6329baf6c650600505ee8ec1c55d54d378c6c201e810b9759f37188a6ea938'
with av.open(str(target)) as f:
    video=f.streams.video[0]
    audio=f.streams.audio[0]
    assert (video.width,video.height,video.frames,video.average_rate)==(3840,2160,33997,60)
    assert (len(f.streams.audio),audio.channels,audio.rate)==(1,2,48000)
    assert abs(video.duration*video.time_base-audio.duration*audio.time_base)<.002
    ns=sum(frame.samples for frame in f.decode(audio=0))
    assert abs(ns/48000-33997/60)<.025
    print('Stereo narration verified, SHA-256',digest(target))
