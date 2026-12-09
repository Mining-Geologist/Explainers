"""Reproducible signed-point Gaussian interpolation and unambiguous cube traversal."""
import numpy as np
from collections import Counter
from functools import lru_cache

C=np.array([(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)])
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
FACES=[(0,1,2,3),(4,5,6,7),(0,9,4,8),(1,10,5,9),(2,11,6,10),(3,8,7,11)]
RNG=np.random.default_rng(9)
n=16
a=np.arange(n)*2*np.pi/n+RNG.uniform(-.05,.05,n)
pos=np.c_[.72*np.cos(a),.72*np.sin(a),RNG.uniform(-.10,.10,n)]
neg=[]
for radius,z,offset in [(.72,.62,.1),(.72,-.62,.2),(1.23,0,.12),(.18,0,.21)]:
    a=np.arange(12)*2*np.pi/12+offset+RNG.uniform(-.04,.04,12)
    neg.extend(np.c_[radius*np.cos(a),radius*np.sin(a),np.full(12,z)+RNG.uniform(-.025,.025,12)])
neg.extend((C*2-1)*1.4)
P=np.vstack([pos,neg])
D=np.r_[np.ones(len(pos)),-np.ones(len(neg))]
L=.5
def kernel(a,b,length=L):
    return np.exp(-np.sum((np.atleast_2d(a)[:,None,:]-np.atleast_2d(b)[None,:,:])**2,axis=-1)/length**2)
K=kernel(P,P)
W=np.linalg.solve(K,D)
RES=float(np.max(np.abs(K@W-D)))
COND=float(np.linalg.cond(K))
assert len(P)==72 and RES<1e-9
def field(q):
    q=np.asarray(q)
    return (kernel(q.reshape(-1,3),P)@W).reshape(q.shape[:-1])
def gradient(q):
    q=np.asarray(q)
    diff=q[:,None,:]-P[None,:,:]
    return np.sum((-2/L**2)*diff*(kernel(q,P)*W[None,:])[:,:,None],axis=1)
Q=np.array([.62,.10,.05])
TERMS=kernel(Q,P).ravel()*W
PARTIAL=np.r_[0.,np.cumsum(TERMS)]
assert abs(PARTIAL[-1]-1.047675881889126)<1e-8
A=np.exp(-1)
W2=np.linalg.solve(np.array([[1,A],[A,1]]),[-1.,1.])
V2=W2*np.exp(-(np.array([.25,-.75]))**2)
@lru_cache(None)
def case(mask):
    crossing={i for i,(a,b) in enumerate(E) if bool(mask&(1<<a))!=bool(mask&(1<<b))}
    graph={i:[] for i in crossing}
    for f in FACES:
        hit=[e for e in f if e in crossing]
        if len(hit) not in (0,2): raise ValueError("Ambiguous face: use a complete MC variant")
        if hit:
            a,b=hit;graph[a].append(b);graph[b].append(a)
    tris=[]
    while graph:
        a=min(graph);loop=[a];prev=None;cur=a
        while True:
            nxt=next(e for e in graph[cur] if e!=prev)
            if nxt==a:break
            loop.append(nxt);prev,cur=cur,nxt
        for e in loop:del graph[e]
        tris.extend((loop[0],loop[i],loop[i+1]) for i in range(1,len(loop)-1))
    return tuple(tris)
def patch(p,v,iso=0.):
    v=np.asarray(v)-iso
    mask=sum(1<<i for i,x in enumerate(v) if x>0)
    def cross(e):
        a,b=E[e]
        return p[a]-v[a]/(v[b]-v[a])*(p[b]-p[a])
    ts=case(mask)
    return np.array([[cross(e) for e in tri] for tri in ts]).reshape(-1,3,3)
@lru_cache(None)
def extract(n):
    g=np.linspace(-1.4,1.4,n+1)
    grid=np.stack(np.meshgrid(g,g,g,indexing="ij"),-1)
    vals=field(grid)
    assert not np.any(vals==0)
    assert max(vals[0].max(),vals[-1].max(),vals[:,0].max(),vals[:,-1].max(),vals[:,:,0].max(),vals[:,:,-1].max())<0
    triangles=[];ids=[];counts=[];masks=[]
    for flat,i in enumerate(np.ndindex(n,n,n)):
        idx=C+np.array(i);v=vals[tuple(idx.T)]
        mask=sum(1<<j for j,x in enumerate(v) if x>0)
        t=patch(grid[tuple(idx.T)],v)
        triangles.extend(t);ids.extend([flat]*len(t));counts.append(len(t));masks.append(mask)
    t=np.array(triangles);ids=np.array(ids)
    # Orient every triangle outward, toward decreasing field.
    normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    grad=gradient(t.mean(1))
    flip=np.sum(normal*grad,axis=1)>0
    t[flip]=t[flip][:,[0,2,1]]
    keys=[tuple(np.round(p,8)) for p in t.reshape(-1,3)]
    edges=Counter(tuple(sorted((a,b))) for j in range(0,len(keys),3) for a,b in ((keys[j],keys[j+1]),(keys[j+1],keys[j+2]),(keys[j+2],keys[j])))
    assert set(edges.values())=={2}
    assert len(set(keys))-len(edges)+len(t)==0
    outward=-gradient(t.mean(1))
    outward/=np.maximum(np.linalg.norm(outward,axis=1,keepdims=True),1e-12)
    return dict(n=n,g=g,grid=grid,vals=vals,tri=t,ids=ids,counts=np.array(counts),masks=np.array(masks),prefix=np.r_[0,np.cumsum(counts)],normals=outward)
COARSE=extract(12)
FINE=extract(24)
assert len(COARSE["tri"])==452 and len(FINE["tri"])==1816
FIRST=int(np.flatnonzero(COARSE["counts"])[0])
assert len(case(1<<6))==1 and len(case((1<<6)|(1<<7)))==2
