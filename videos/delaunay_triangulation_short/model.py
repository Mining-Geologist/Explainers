"""Original incremental planar triangulation and Lawson edge flips.
Verified against SciPy's Delaunay and the global empty circumcircle property.
Fixed generic sample set; float predicates are educational, not robust predicates
for arbitrary degenerate inputs.
"""
import numpy as np
from scipy.spatial import Delaunay
from collections import defaultdict
rng=np.random.default_rng(51)
a=np.arange(12)*np.pi/6+.05
P=np.vstack([np.c_[1.26*np.cos(a),1.26*np.sin(a)],
    np.array([(x,y) for x in np.linspace(-.78,.78,6) for y in np.linspace(-.78,.78,6)])+rng.uniform(-.085,.085,(36,2))])
P[12:]=P[12:][rng.permutation(36)]
def orient(a,b,c):
    x,y=b-a;u,v=c-a;return x*v-y*u
def ccw(t):
    a,b,c=t;return (a,b,c) if orient(*P[list(t)])>0 else (a,c,b)
def circle(points):
    a,b,c=np.asarray(points)
    o=np.linalg.solve(2*np.array([b-a,c-a]),np.array([b@b-a@a,c@c-a@a]))
    return o,float(np.linalg.norm(a-o))
def angle(a,b,c):
    u=a-b;v=c-b
    return float(np.degrees(np.arccos(np.clip(np.dot(u,v)/np.linalg.norm(u)/np.linalg.norm(v),-1,1))))
def angles(q):
    return [angle(q[(i+1)%3],q[i],q[(i+2)%3]) for i in range(3)]
def minimum(ts):
    return min(min(angles(P[list(t)])) for t in ts)
T=[(0,i,i+1) for i in range(1,11)];BUILD=[tuple(T)]
for i in range(12,len(P)):
    j=next(j for j,t in enumerate(T) if all(orient(P[t[k]],P[t[(k+1)%3]],P[i])>0 for k in range(3)))
    a,b,c=T.pop(j)
    T.extend([ccw((a,b,i)),ccw((b,c,i)),ccw((c,a,i))]);BUILD.append(tuple(T))
HISTORY=[tuple(T)];FLIPS=[]
while True:
    edges=defaultdict(list)
    for j,t in enumerate(T):
        for k in range(3):edges[tuple(sorted((t[k],t[(k+1)%3])))].append(j)
    for (a,b),js in sorted(edges.items()):
        if len(js)!=2:continue
        j,k=js;c=next(x for x in T[j] if x not in (a,b));d=next(x for x in T[k] if x not in (a,b))
        if orient(P[c],P[d],P[a])*orient(P[c],P[d],P[b])>=-1e-12:continue
        o,r=circle(P[list(T[j])]);delta=r*r-np.sum((P[d]-o)**2)
        if delta<=1e-10:continue
        old=(T[j],T[k]);new=(ccw((c,d,a)),ccw((d,c,b)));T[j],T[k]=new
        FLIPS.append(((a,b),(c,d),old,new));HISTORY.append(tuple(T));break
    else:break
    assert len(FLIPS)<10000
FINAL=np.array(T)
assert len(P)==48 and len(FLIPS)==101 and len(FINAL)==82
assert {tuple(sorted(t)) for t in T}=={tuple(sorted(t)) for t in Delaunay(P).simplices}
assert all(np.min(np.sum((P[[i for i in range(len(P)) if i not in t]]-o)**2,axis=1)-r*r)>-1e-8 for t in T for o,r in [circle(P[list(t)])])
MIN_ANGLES=np.array([minimum(t) for t in HISTORY])
assert np.min(np.diff(MIN_ANGLES))>-1e-8
Q=np.array([[-.85,-.65],[.85,-.55],[.72,.78],[-.6,.28]])
BEFORE=((0,1,2),(0,2,3));AFTER=((0,1,3),(1,2,3))
O,R=circle(Q[list(BEFORE[0])])
assert np.linalg.norm(Q[3]-O)<R
for t in AFTER:
    o,r=circle(Q[list(t)])
    assert np.linalg.norm(Q[next(i for i in range(4) if i not in t)]-o)>r
OPP=angle(Q[0],Q[1],Q[2])+angle(Q[0],Q[3],Q[2])
assert OPP>180
def height(x,y):
    return .82*np.exp(-((x+.35)**2+(y-.25)**2)/.32)+.55*np.exp(-((x-.65)**2+(y+.48)**2)/.24)+.12*np.sin(5*x+2*y)
Z=height(P[:,0],P[:,1]);XYZ=np.c_[P,Z]
# Locate an actual query inside a large triangle; evaluate its barycentric height.
A=np.array([abs(orient(*P[t])) for t in FINAL])
QUERY_TRI=FINAL[np.argmax(A)];BARY=np.array([.22,.35,.43])
QUERY=BARY@XYZ[QUERY_TRI]
