"""Fully grown isolation trees on one original synthetic dataset.
The teaching example deliberately uses the entire small dataset per tree.
"""
import numpy as np
P=np.array([[c*.38+(r%3)*.035,r*.37+(c%3)*.027] for r in range(5) for c in range(5)]+[[4.4,2.4]],float)
NORMAL=12
OUT=25
BOUNDS=(-.35,4.8,-.35,2.85)
def grow(seed):
    state=seed&0xffffffff
    def rng():
        nonlocal state
        state=(1664525*state+1013904223)&0xffffffff
        return state/4294967296
    depth=np.zeros(len(P),int)
    events=[]
    def visit(ids,d,b):
        if len(ids)==1:
            depth[ids[0]]=d
            return
        values=P[ids]
        lo=values.min(axis=0);hi=values.max(axis=0)
        dims=np.flatnonzero(hi-lo>1e-12)
        a=int(dims[int(rng()*len(dims))])
        cut=float(lo[a]+(hi[a]-lo[a])*(.000001+.999998*rng()))
        left=[i for i in ids if P[i,a]<cut]
        right=[i for i in ids if P[i,a]>=cut]
        assert left and right
        bl=list(b);br=list(b);bl[a*2+1]=cut;br[a*2]=cut
        events.append((tuple(ids),a,cut,tuple(b),tuple(left),tuple(right),tuple(bl),tuple(br)))
        visit(left,d+1,bl);visit(right,d+1,br)
    visit(list(range(len(P))),0,BOUNDS)
    return depth,events
TREES=[grow(1 if i==0 else (i*2654435761)&0xffffffff) for i in range(64)]
DEPTH=np.array([x[0] for x in TREES])
TRACE=[e for e in TREES[0][1] if NORMAL in e[0]]
MEAN=DEPTH.mean(axis=0)
assert DEPTH[0,OUT]==1 and DEPTH[0,NORMAL]==6
assert len(TRACE)==6
assert np.isclose(MEAN[OUT],1.78125) and np.isclose(MEAN[NORMAL],6.3125)
assert int(np.argmin(MEAN))==OUT
