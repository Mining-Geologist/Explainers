"""Orthographic camera, z-buffered solids and vector ink at delivery resolution."""
import ctypes as ct, math, skia as sk, numpy as np
from functools import lru_cache
from pathlib import Path
from numpy import sin,cos,pi
lib=ct.CDLL(str(Path(__file__).resolve().with_name('depth.so')))
lib.draw.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_float,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_int]
lib.draw.restype=None
def rgb(s):return np.array(list(bytes.fromhex(s)),float)
W,C,G,P,B,D,R,T,M,INK=map(rgb,'f2f5f3 63e9d6 ffd079 c4a2ff 70a9ff 7191a6 ff8863 cfad79 adc4d4 08111f'.split())
def mix(a,b,t):return (1-t)*a+t*b
def lim(x):return min(1.,max(0.,float(x)))
def ease(x):
    x=lim(x);return x*x*(3-2*x)
def ramp(v,a,b,pal):
    x=np.clip((np.asarray(v)-a)/(b-a),0,1)*(len(pal)-1)
    i=np.minimum(x.astype(int),len(pal)-2);f=(x-i)[...,None]
    return mix(pal[i],pal[i+1],f)
def grade(g):return ramp(g,0,3,np.array([rgb(x) for x in '394485 3388c0 39c6bf c7df79 ffb04f ff5754'.split()]))
def var(g):return ramp(g,0,.14,np.array([rgb(x) for x in '39277d 8553bb e580bf ffc8df'.split()]))
def signed(g):return ramp(g,-1,1,np.array([rgb('4479db'),W,rgb('ff8252')]))
def color(c,a=1):return sk.Color(int(c[0]),int(c[1]),int(c[2]),int(255*lim(a)))
@lru_cache(None)
def font(sz,face):
    names=['DejaVuSans','DejaVuSans-Bold','DejaVuSerif','DejaVuSansMono','DejaVuSerif-Italic']
    path='/usr/share/fonts/truetype/dejavu/'+names[face]+'.ttf'
    f=sk.Font(sk.Typeface.MakeFromFile(path),sz)
    f.setSubpixel(True);f.setHinting(sk.FontHinting.kNone)
    return f
def paint(c,a,w=0):
    p=sk.Paint(Color=color(c,a),AntiAlias=True)
    if w:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p
def pts(q):return list(map(tuple,np.asarray(q)[:,:2].tolist()))
def ring(r,z=0,n=100):
    a=np.linspace(0,2*pi,n);return np.c_[r*cos(a),r*sin(a),a*0+z]
def quads(g):return np.stack([g[:-1,:-1],g[1:,:-1],g[1:,1:],g[:-1,1:]],2).reshape(-1,4,3)
cube=np.array([[x,y,z] for z in [-.5,.5] for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
faces=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
edges=np.array([(i,i//4*4+(i+1)%4) for i in range(8)]+[(i,i+4) for i in range(4)])
class Scene:
 def __init__(s,width):
    s.k=width/1600;s.width=width;s.height=width*9//16
    s.buf=np.empty((s.height,width,4),np.uint8)
    s.su=sk.Surface(s.buf,colorType=sk.ColorType.kBGRA_8888_ColorType)
    s.c=s.su.getCanvas();s.c.scale(s.k,s.k)
    s.c.clear(color(INK));s.c.drawPaint(sk.Paint(Shader=sk.GradientShader.MakeRadial((1000,390),1000,[color(rgb('152942')),color(rgb('070e1b'))])))
 def camera(s,target,height,az,el,x=1035,y=457):
    s.t=np.array(target);s.scale=900/height;s.o=np.array([x,y,0])
    s.rot=np.array([[cos(az),sin(az),0],[sin(az)*sin(el),-cos(az)*sin(el),-cos(el)],[sin(az)*cos(el),-cos(az)*cos(el),sin(el)]])
    s.eye=s.rot[2]
 def p(s,q):return (np.asarray(q)-s.t)@s.rot.T*s.scale+s.o
 def txt(s,x,y,z,size=26,c=W,a=1,f=0,align=0,mw=0):
    a*=getattr(s,"text_alpha",1)
    if a<=.002:return
    z=str(z);ft=font(size,f);width=ft.measureText(z)
    if mw and width>mw:ft=font(round(size*mw/width,1),f);width=ft.measureText(z)
    s.c.drawString(z,x-width*align,y,ft,paint(c,a))
 def line(s,q,c=M,w=2,a=1,fill=False):
    if a<=.001 or len(q)<2:return
    p=sk.Path();p.addPoly(pts(q),fill);s.c.drawPath(p,paint(c,a,0 if fill else w))
 def lines(s,q,c=M,w=1,a=1):
    if a>.001 and len(q):s.c.drawPoints(sk.Canvas.kLines_PointMode,pts(np.asarray(q).reshape(-1,np.shape(q)[-1])),paint(c,a,w))
 def dot(s,q,r=5,c=W,a=1,glow=False):
    if a<.002 or r<=0:return
    x,y=q[:2]
    if glow:
        for j in [3.7,2.3,1.6]:s.c.drawCircle(x,y,j*r,paint(c,a*.075))
    s.c.drawCircle(x,y,r,paint(c,a))
 def dots(s,p,r=4,c=W,a=1):
    if not len(p) or a<=.002:return
    q=s.p(p)
    if np.ndim(c)==1:s.c.drawPoints(sk.Canvas.kPoints_PointMode,pts(q),paint(c,a,2*r));return
    for i in np.argsort(q[:,2]):s.dot(q[i],r,c[i],a)
 def path(s,q,*args):s.line(s.p(q),*args)
 def arrow(s,p,q,c,a=1,w=4):
    x,y=s.p([p,q])[:,:2];d=y-x;d=d/max(.1,np.linalg.norm(d));e=d[::-1]*[-1,1]
    s.line([x,y-10*d],c,w,a);s.line([y,y-19*d+7*e,y-19*d-7*e],c,1,a,True)
 def solid(s,q,c,a=1,shade=True):
    if not len(q) or a<.004:return
    q=np.asarray(q);c=np.broadcast_to(c,(len(q),3))
    if shade:
        norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-12)
        light=norm@(-.5*s.rot[0]-.78*s.rot[1]+.36*s.eye)
        c=c*(.44+.55*np.abs(light[:,None]))+np.array([22,38,49])*(1-np.abs(norm@s.eye[:,None]))**2
    v=s.p(q)
    if q.shape[1]==4:v=v[:,[0,1,2,0,2,3]].reshape(-1,3,3);c=np.repeat(c,2,axis=0)
    v=np.ascontiguousarray(v,np.float32);c=np.ascontiguousarray(np.clip(c,0,255),np.uint8)
    lib.draw(s.buf.ctypes.data,s.width,s.height,s.k,len(v),v.ctypes.data,c.ctypes.data,int(lim(a)*255))
 def blocks(s,p,c,a=1,size=13.56):
    if a<.004 or not len(p):return
    ix=faces[[int(s.eye[2]>0),2+2*int(s.eye[1]>0),3+2*int(s.eye[0]<0)]]
    q=np.asarray(p)[:,None,None,:]+size*cube[ix][None]
    s.solid(q.reshape(-1,4,3),np.repeat(np.broadcast_to(c,(len(p),3)),3,axis=0),a)
 def box(s,p,size,c=D,a=.5,w=1.4):
    s.lines(s.p((p+cube*size)[edges]),c,w,a)
 def grid(s,z=0,a=.25):
    v=np.arange(-150,151,25);q=np.array([[[-150,i,z],[150,i,z]] for i in v])
    s.lines(s.p(np.concatenate([q,q[:,:,[1,0,2]]])),D,1.1,a)
 def legend(s,title,func=grade,hi=3,a=1,x=74,y=709):
    s.txt(x,y,title,23,M,a)
    for j in range(88):s.c.drawRect(skc(x+4*j,y+18,4.2,9),paint(func(hi*j/87),a))
    for j in range(4):s.txt(x+j*117,y+56,f'{hi*j/3:.2f}' if hi<1 else str(j),19,W,a,3,.5)
def skc(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
