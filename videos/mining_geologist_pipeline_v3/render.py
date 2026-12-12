import sys,time
from film import *
from PIL import Image
def frame(sec,width):
    k=np.searchsorted(START,sec,side='right')-1
    s=Scene(width);stage(s,k,sec-START[k])
    return s.buf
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
        i,count=map(int,args);edges=np.linspace(0,START[-1],count+1).round().astype(int)
        encode(dest,int(w),60,edges[i],edges[i+1])
    elif op=='clip':encode(dest,int(w),*map(int,args))
