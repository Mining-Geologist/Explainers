"""Deterministic two-moons example, pure NumPy DBSCAN and Lloyd iterations."""
import numpy as np
from collections import deque
t=np.linspace(0,np.pi,15)
P=np.vstack([np.column_stack([np.cos(t),np.sin(t)]),
             np.column_stack([1-np.cos(t),.5-np.sin(t)]),
             [[-1.25,-.75],[1.9,1.12],[.35,1.48]]])
D=np.linalg.norm(P[:,None]-P[None,:],axis=2)
EPS=.26
MIN=3
def dbscan(eps):
    neighbors=[np.flatnonzero(row<=eps).tolist() for row in D]
    core=np.array([len(n)>=MIN for n in neighbors])
    z=np.full(len(P),-1,int)
    visited=set();events=[];cluster=0
    for seed in range(len(P)):
        if seed in visited:continue
        visited.add(seed)
        if not core[seed]:continue
        z[seed]=cluster
        queue=deque([seed]);expanded=set()
        while queue:
            p=queue.popleft()
            if p in expanded:continue
            expanded.add(p)
            added=[]
            for j in neighbors[p]:
                visited.add(j)
                if z[j]==-1:z[j]=cluster;added.append(j)
                if core[j] and j not in expanded:queue.append(j)
            events.append((cluster,p,tuple(added)))
        cluster+=1
    return z,core,neighbors,events
Z,CORE,NEIGHBORS,EVENTS=dbscan(EPS)
assert np.array_equal(Z,np.repeat([0,1,-1],[15,15,3]))
assert int(CORE.sum())==26
assert len(NEIGHBORS[7])==3 and len(NEIGHBORS[0])==2 and len(NEIGHBORS[30])==1
SMALL=dbscan(.12)[0];LARGE=dbscan(.55)[0]
assert (SMALL==-1).all() and len(set(LARGE[:30]))==1 and LARGE[0]>=0
C=np.array([[-.5,.5],[1.5,0.]])
KSTEPS=[]
for _ in range(12):
    a=np.argmin(np.linalg.norm(P[:,None]-C[None,:],axis=2),axis=1)
    KSTEPS.append((C.copy(),a.copy()))
    new=np.array([P[a==j].mean(axis=0) for j in range(2)])
    if np.allclose(new,C):break
    C=new
assert len(set(KSTEPS[-1][1][:15]))==2
assert len(set(KSTEPS[-1][1][15:30]))==2
