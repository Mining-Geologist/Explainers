"""Generate narration first; actual clip lengths determine the Remotion timeline."""
import json
import math
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

FPS = 24
LINES = [
  "Imagine two identical clocks. One stays far from a black hole, while the other hovers closer. They begin ticking together.",
  "Einstein's general relativity tells us that mass changes the geometry of spacetime. Near a black hole, that change is enormous.",
  "Watch the two clocks. Compared with the distant clock, the one hovering near the black hole ticks more slowly.",
  "For a non-spinning black hole, at four thirds of the event horizon radius, a hovering clock ticks at half the rate of a clock very far away.",
  "That means two hours can pass far away while only one hour passes near the black hole. But locally, every second feels perfectly normal.",
  "The closer a hovering clock gets to the event horizon, the slower it appears to a distant observer. Time itself isn't universal."
]
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")

def trim_edges(samples, rate):
    # 10 ms peak envelope; keep short breathing room around real speech.
    samples = np.asarray(samples, dtype=np.float32).reshape(-1)
    hop = max(1, rate // 100)
    peaks = np.array([np.max(np.abs(samples[i:i+hop])) for i in range(0,len(samples),hop)])
    threshold = max(0.0015, float(peaks.max()) * 0.018)
    active = np.flatnonzero(peaks >= threshold)
    if not len(active):
        raise ValueError("Empty narration")
    start = max(0, int(active[0])*hop-int(rate*.045))
    end = min(len(samples), (int(active[-1])+1)*hop+int(rate*.065))
    return samples[start:end]

def soften(samples, rate):
    samples = samples.copy()
    n = min(len(samples)//2, int(rate*.008))
    if n:
        fade = np.linspace(0,1,n,dtype=np.float32)
        samples[:n] *= fade
        samples[-n:] *= fade[::-1]
    return samples

chunks = []
beats = []
cursor = 0
rate = None
for i, line in enumerate(LINES):
    samples, sr = k.create(line, voice="am_michael", speed=1.08, lang="en-us")
    if rate is None: rate = sr
    assert rate == sr and rate % FPS == 0
    samples = soften(trim_edges(samples, rate), rate)
    # No fixed-length padding. Short natural bridge, with the animation still moving.
    lead = round(rate*.10) if i == 0 else 0
    gap = round(rate*(.15 if i < len(LINES)-1 else .38))
    start = cursor
    speech_start = start + lead
    speech_end = speech_start + len(samples)
    chunk = np.concatenate([np.zeros(lead,dtype=np.float32),samples,np.zeros(gap,dtype=np.float32)])
    chunks.append(chunk)
    cursor += len(chunk)
    beats.append(dict(text=line,startFrame=round(start*FPS/rate),speechStartFrame=round(speech_start*FPS/rate),speechEndFrame=round(speech_end*FPS/rate),endFrame=round(cursor*FPS/rate)))
    print(f"Beat {i+1}: speech {len(samples)/rate:.2f}s, bridge {gap/rate:.2f}s")
    if i: assert (speech_start - previous_end)/rate <= .20
    previous_end = speech_end
frames = math.ceil(cursor*FPS/rate)
audio = np.concatenate(chunks)
audio = np.pad(audio,(0,frames*(rate//FPS)-len(audio)))
sf.write("voice.wav",audio,rate)
beats[-1]["endFrame"] = frames
Path("timing.json").write_text(json.dumps(dict(fps=FPS,durationInFrames=frames,beats=beats),indent=2)+"\n")
print(f"Speech-driven duration: {frames/FPS:.2f}s; {frames} frames")

# Original low-volume ambient underscore; no samples or external music.
t = np.arange(len(audio),dtype=np.float64)/rate
music = np.zeros_like(t)
for j,f in enumerate([130.81,164.81,196.0,261.63,329.63]):
    music += .008*np.sin(2*np.pi*f*t + .3*np.sin(2*np.pi*.07*t+j))*(.65+.35*np.sin(2*np.pi*(.05+j*.009)*t+j))
for j,start in enumerate(np.arange(0,len(t)/rate,0.75)):
    offset = int(start*rate)
    u = t[:min(len(t)-offset,int(rate*1.2))]
    f = [392,523.25,440,659.25,523.25,392,329.63,440][j%8]
    music[offset:offset+len(u)] += .014*np.sin(2*np.pi*f*u)*np.exp(-4*u)*np.minimum(1,u*80)
music *= np.minimum(1,t*2)*np.minimum(1,np.maximum(0,(t[-1]-t)*2))
sf.write("music.wav",music.astype(np.float32),rate)
