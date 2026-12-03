"""Generate narration first; actual clip lengths determine the Remotion timeline."""
import json
import math
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

FPS = 30
LINES = [
  "This line is supposed to predict these dots, but look how badly it fits. How can a machine improve it?",
  "First, measure each prediction error. Square the errors so they cannot cancel each other out.",
  "Now average those squared errors. Try different slopes, and the loss traces out a valley.",
  "To find the bottom, look at the gradient. It points uphill, so take a small step in the opposite direction.",
  "Repeat that same update. Watch the line move toward the data as the loss falls with every step.",
  "And there it is. Gradient descent turns a bad guess into a better model, one small step at a time."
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
    samples, sr = k.create(line, voice="am_michael", speed=1.03, lang="en-us")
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
