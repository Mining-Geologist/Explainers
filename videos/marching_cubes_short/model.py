"""Original face-connectivity case generator for unambiguous marching-cubes cells.
No external lookup table or mesh asset. Ambiguous face patterns are rejected,
not silently resolved. The chosen torus grids contain no such patterns.
"""
import numpy as np
from functools import lru_cache
from collections import Counter
C=np.array([(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)])
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
FACES=[(0,1,2,3),(4,5,6,7),(0,9,4,8),(1,10,5,9),(2,11,6,10),(3,8,7,11)]
def field(p):
    x,y,z=np.moveaxis(np.asarray(p),-1,0)
    return .36**2-((np.hypot(x,y)-.72)**2+z*z)
@lru_cache(None)
def case(mask):
    crossing={i for i,(a,b) in enumerate(E) if bool(mask&(1<<a))!=bool(mask&(1<<b))}
    graph={i:[] for i in crossing}
    for f in FACES:
        hit=[e for e in f if e in crossing]
        assert len(hit) in (0,2), 'Ambiguous face outside teaching example'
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
def cell(p,v):
    mask=sum(1<<i for i,x in enumerate(v) if x>0)
    tri=case(mask)
    if not tri:return np.empty((0,3,3))
    def cross(e):
        a,b=E[e];return p[a]+(-v[a]/(v[b]-v[a]))*(p[b]-p[a])
    return np.array([[cross(e) for e in t] for t in tri])
@lru_cache(None)
def extract(n):
    g=np.linspace(-1.2,1.2,n+1)
    grid=np.stack(np.meshgrid(g,g,g,indexing='ij'),axis=-1);vals=field(grid)
    assert not np.any(vals==0)
    all_t=[];all_cells=[]
    for i in np.ndindex(n,n,n):
        idx=C+np.array(i);v=vals[tuple(idx.T)]
        if np.all(v>0) or np.all(v<0):continue
        t=cell(grid[tuple(idx.T)],v)
        all_t.extend(t);all_cells.extend([i]*len(t))
    t=np.array(all_t);cells=np.array(all_cells)
    keys=[tuple(np.round(p,9)) for p in t.reshape(-1,3)]
    edges=Counter(tuple(sorted((a,b))) for j in range(0,len(keys),3) for a,b in ((keys[j],keys[j+1]),(keys[j+1],keys[j+2]),(keys[j+2],keys[j])))
    assert set(edges.values())=={2}
    assert len(set(keys))-len(edges)+len(t)==0
    assert np.max(np.abs(field(t))) < .06
    return t,cells
COARSE,COARSE_IDS=extract(12)
FINE,FINE_IDS=extract(24)
assert len(COARSE)==720 and len(FINE)==2944
assert len(case(1<<6))==1 and len(case((1<<6)|(1<<7)))==2
