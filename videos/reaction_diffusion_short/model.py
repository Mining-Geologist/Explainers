"""Original Gray-Scott finite-difference model; periodic boundaries, dx=dt=1.
All frames are numerical solution snapshots; no painted texture or canned image.
"""
import numpy as np
from functools import lru_cache
N=128
DU,DV=.16,.08
PARAMS=((.029,.057),(.035,.062),(.0545,.062))
STRIDE=20
STEPS=5500
def initial():
    rng=np.random.default_rng(7)
    y,x=np.ogrid[:N,:N]
    u=np.ones((N,N));v=np.zeros_like(u)
    for cx,cy in ((64,64),(30,35),(93,90)):
        mask=(x-cx)**2+(y-cy)**2<8**2
        u[mask]=.5;v[mask]=.5+rng.uniform(-.015,.015,mask.sum())
    return u,v
def lap(a):
    return np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1)-4*a
def step(u,v,f,k,reaction=True):
    if reaction:
        r=u*v*v
        return u+DU*lap(u)-r+f*(1-u),v+DV*lap(v)+r-(f+k)*v
    return u+DU*lap(u),v+DV*lap(v)
@lru_cache(maxsize=4)
def simulate(f,k,reaction=True):
    u,v=initial();snap=[np.stack([u,v]).astype(np.float32)]
    mass=v.sum()
    for t in range(1,STEPS+1):
        u,v=step(u,v,f,k,reaction)
        if t%STRIDE==0:
            assert np.isfinite(u).all() and np.isfinite(v).all()
            assert u.min()>=-1e-9 and v.min()>=-1e-9
            snap.append(np.stack([u,v]).astype(np.float32))
    if reaction:assert v.std()>.05 and v.max()>.2
    else:assert abs(v.sum()-mass)<1e-6 and v.std()<.008
    return np.asarray(snap)
def sample(t,f,k,reaction=True):
    s=simulate(f,k,reaction);q=np.clip(t/STRIDE,0,len(s)-1)
    i=int(q);j=min(i+1,len(s)-1)
    return s[i]*(1-q+i)+s[j]*(q-i)
