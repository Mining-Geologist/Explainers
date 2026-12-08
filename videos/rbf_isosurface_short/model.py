"""Gaussian RBF interpolation and numerical level-set extraction, original example."""
import numpy as np
from functools import lru_cache
rng=np.random.default_rng(7)
xy=np.array([(x,y) for x in np.linspace(-1.02,1.02,5) for y in np.linspace(-1.02,1.02,5)])+rng.uniform(-.06,.06,(25,2))
z=.52*np.sin(2.4*xy[:,0])*np.cos(1.9*xy[:,1])+.16*xy[:,1]
P=np.vstack([np.c_[xy,z+.27],np.c_[xy,z-.27]])
D=np.r_[np.ones(25),-np.ones(25)]
L=.72
def kernel(a,b):
    a=np.atleast_2d(a);b=np.atleast_2d(b)
    return np.exp(-np.sum((a[:,None,:]-b[None,:,:])**2,axis=-1)/L**2)
K=kernel(P,P)
W=np.linalg.solve(K,D)
def field(q):
    q=np.asarray(q); shape=q.shape[:-1]
    return (kernel(q.reshape(-1,3),P)@W).reshape(shape)
assert np.max(np.abs(field(P)-D))<1e-10
G=np.linspace(-1.2,1.2,25)
GRID=np.stack(np.meshgrid(G,G,G,indexing="ij"),axis=-1)
F=field(GRID)
assert np.sum((P[:,2]>0)!=(D>0))==11
# Check actual linear separability using SciPy (a Manim dependency).
from scipy.optimize import linprog
assert linprog(np.zeros(4),A_ub=-D[:,None]*np.c_[P,np.ones(len(P))],b_ub=-np.ones(len(P)),bounds=[(None,None)]*4,method="highs").status==2
@lru_cache(maxsize=128)
def mesh(level=0.):
    # This example has one z-edge crossing per column for the displayed levels.
    # Extract by interpolation on those edges; triangulate neighboring columns.
    # Not a general-purpose marching cubes implementation.
    s=F>level
    assert np.all(s[:,:,-1]) and not np.any(s[:,:,0])
    assert np.all(np.sum(s[:,:,1:]!=s[:,:,:-1],axis=2)==1)
    i,j=np.indices((len(G),len(G)))
    k=np.argmax(s,axis=2)-1
    a=F[i,j,k];b=F[i,j,k+1]
    t=(level-a)/(b-a)
    zz=G[k]+t*(G[k+1]-G[k])
    vertices=np.stack([GRID[:,:,0,0],GRID[:,:,0,1],zz],axis=-1)
    triangles=np.concatenate([np.stack([vertices[:-1,:-1],vertices[1:,:-1],vertices[1:,1:]],axis=2).reshape(-1,3,3),np.stack([vertices[:-1,:-1],vertices[1:,1:],vertices[:-1,1:]],axis=2).reshape(-1,3,3)])
    assert np.max(np.abs(field(vertices)-level))<.025
    return triangles
for level in (-.12,0.,.12):mesh(level)
