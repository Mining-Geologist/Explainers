"""Prepare isolated narration takes. Detect pauses near sentence boundaries for cueing."""
import wave,re,json,subprocess,sys
import numpy as np
from pathlib import Path
from scipy.optimize import linear_sum_assignment
base=Path(__file__).resolve().parent
folder=Path(sys.argv[1])
parts=(base/'script.txt').read_text().strip().split('\n\n')
sr=48000
def timestamp(t):
    t=round(t*1000)
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
with wave.open(str(folder/'voice.wav'),'wb') as f:
    f.setparams((1,2,sr,0,"NONE","NONE"))
    times=[];sub=[];notes=['# Where gold could be','', '## Sequential Gaussian simulation','']
    for i,part in enumerate(parts):
        audio=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(folder/f'{i}.mp3'),'-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32)
        def levels(x):return np.sqrt(np.mean(x[:len(x)//480*480].reshape(-1,480)**2,axis=1))
        rms=levels(audio)
        active=np.where(rms>.006)[0]
        audio=audio[max(active[0]-10,0)*480:(active[-1]+16)*480]
        rms=levels(audio);nsec=len(audio)/sr
        a,b=np.where(np.diff(np.r_[0,(rms<.009).astype(int),0])==1)[0],np.where(np.diff(np.r_[0,(rms<.009).astype(int),0])==-1)[0]
        mid=(a+b)/200;length=(b-a)/100
        sent=re.split(r'(?<=[.!?]) +',part)
        w=np.array([len(t.split())+.055*len(t)+.8 for t in sent])
        guess=np.cumsum(w)[:-1]/w.sum()*nsec
        cuts=[0.]
        for k,v in enumerate(guess):
            lo=(guess[k-1]+v)/2 if k else v*.4
            hi=((guess[k+1] if k+1<len(guess) else nsec)+v)/2
            ix=np.where((mid>lo)&(mid<hi)&(length>=.10)&(abs(mid-v)<1.65))[0]
            cuts.append(float(mid[ix[np.argmin(abs(mid[ix]-v)-3.4*np.minimum(length[ix],.48))]]) if len(ix) else float(v))
        cuts.append(nsec)
        pre=.48 if i else .92
        duration=np.ceil((nsec+pre+(.62 if i!=23 else 2.25))*60)/60
        t0=f.getnframes()/sr
        times.append(dict(start=t0,duration=duration,cues=np.round(np.array(cuts)+pre,4).tolist()))
        notes.extend([f'**{timestamp(t0)[3:8]}**  '+part,''])
        for t,l,r in zip(sent,cuts,cuts[1:]):
            sub.extend([str(1+len(sub)//4),timestamp(t0+pre+l)+' --> '+timestamp(t0+pre+r-.018),t,''])
        rms0=np.sqrt(np.mean(rms[rms>.01]**2));peak=abs(audio).max()
        gain=min(.137/rms0,.91/peak)
        out=np.zeros(round(sr*duration));start=round(pre*sr)
        out[start:start+len(audio)]=audio*gain
        f.writeframes((out*32767).astype('<i2').tobytes())
        print(i,round(t0,2),round(nsec,2),'wpm',round(60*len(part.split())/nsec), 'rms',round(rms0*gain,3),times[-1]['cues'])
    print(f.getnframes()/sr)
(base/'timing.json').write_text(json.dumps(times,indent=2))
(base/'Script.md').write_text('\n'.join(notes))
(base/'SGS.srt').write_text('\n'.join(sub))
