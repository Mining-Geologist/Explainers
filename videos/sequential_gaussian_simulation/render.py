import sys,time
from film import *
from PIL import Image
timing=json.loads((base/'timing.json').read_text())
DUR=np.array([r['duration'] for r in timing])
START=np.r_[np.array([r['start'] for r in timing]),DUR.sum()]
TOTAL=round(START[-1]*60)
# Keys align mathematical beats with the start of particular spoken sentences.
anchors={
 0:[.0,.16,.26,.39,.54,.665,.73,1],
 1:[0,.11,.2,.34,.55,.73,1],
 2:[0,.11,.21,.31,.54,.76,1],
 3:[0,.05,.22,.36,.44,.57,1],
 4:[0,.18,.29,.43,.5,.61,.86,1],
 5:[0,.10,.2,.31,.49,.71,1],
 6:[0,.07,.32,.46,.55,.65,.76,1],
 7:[0,.1,.19,.4,.61,.68,1],
 8:[0,.2,.4,.65,.72,1],
 9:[0,.06,.2,.38,.51,.74,1],
 10:[0,.13,.38,.5,.63,1],
 11:[0,.15,.36,.6,.78,1],
 12:[0,.19,.32,.49,.6,.68,1],
 13:[0,.085,.18,.36,.52,.62,.78,.9,1],
 14:[0,.1,.29,.46,.59,.78,.93,1],
 15:[0,.08,.23,.42,.64,.76,1],
 16:[0,.18,.32,.46,.6,.73,1],
 17:[0,.08,.35,.63,.73,.8,1],
 18:[0,.14,.24,.45,.61,.78,1],
 19:[0,.1,.35,.53,.61,.72,1],
 20:[0,.15,.23,.34,.52,.58,.68,.8,.91,1],
 21:[0,.08,.32,.43,.62,.78,1],
 22:[0,.055,.21,.48,.60,.68,1],
 23:[0,.07,.14,.21,.4,.515,.68,.82,1]}
def visual(k,local,width):
    s=Scene(width)
    cue=timing[k]['cues']
    t=np.interp(local,cue,anchors[k])
    s.text_alpha=(ease(local/.45) if k else 1)*(ease((DUR[k]-local)/.48) if k<23 else 1)
    stage(s,k,t,START[k]+local)
    return s.buf
def frame(sec,width):
    k=min(23,max(0,np.searchsorted(START,sec,side='right')-1))
    dt=sec-START[k];end=START[k+1]-sec
    buf=visual(k,dt,width)
    if k==23 and end<1.3:buf[:,:,:3]=(buf[:,:,:3]*np.float32(ease(end/1.3))).astype(np.uint8)
    if k>0 and dt<.42 or k<23 and end<.42:
        if dt<.42:j=k-1;u=dt
        else:j=k;u=-end
        other=visual(k-1,DUR[k-1],width) if dt<.42 else visual(k+1,0,width)
        target=sk.Surface(buf,colorType=sk.ColorType.kBGRA_8888_ColorType)
        target.getCanvas().drawImage(sk.Image.fromarray(other,colorType=sk.ColorType.kBGRA_8888_ColorType),0,0,paint=sk.Paint(Alphaf=ease((.42-abs(u))/.84)))
    return buf
def stills(folder,width,times):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    for sec in times:
        im=frame(sec,width)
        Image.fromarray(im[:,:,2::-1]).save(folder/f'{sec:06.1f}.jpg',quality=94,subsampling=0)
def encode(dest,width,fps,begin,end):
    import av
    out=av.open(dest,'w');st=out.add_stream('libx264',rate=fps)
    st.width=width;st.height=width*9//16;st.pix_fmt='yuv420p'
    st.options={'preset':'veryfast','crf':'16','threads':'4','x264-params':'keyint=120:scenecut=0'}
    start=time.time()
    for i in range(round((end-begin)*fps)):
        buf=frame(begin+i/fps,width)
        f=av.VideoFrame.from_numpy_buffer(buf,format='bgra');f.pts=i
        for pkt in st.encode(f):out.mux(pkt)
        if i%240==0:print(dest,i,round(time.time()-start,1),flush=True)
    for pkt in st.encode():out.mux(pkt)
    out.close()
if __name__=='__main__':
    op,dest,w,*args=sys.argv[1:]
    if op=='frames':stills(dest,int(w),list(map(float,args)))
    elif op=='preview':stills(dest,int(w),np.concatenate([a+b*np.array([.16,.37,.55,.74,.91]) for a,b in zip(START,DUR)]))
    elif op=='chunk':
        i,count=map(int,args);edges=np.linspace(0,START[-1],count+1).round();edges[-1]=TOTAL/60
        encode(dest,int(w),60,edges[i],edges[i+1])
    elif op=='clip':encode(dest,int(w),*map(int,args))
