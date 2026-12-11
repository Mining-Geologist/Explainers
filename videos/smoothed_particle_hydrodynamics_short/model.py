"""Educational weakly compressible 2D SPH dam break, unit out-of-plane depth.
Wendland C2 kernel with support H, symmetric pressure and viscous pair forces,
semi-implicit Euler, simplified reflective wall boundaries and nonnegative EOS.
Not a validated engineering CFD solver.
"""
import numpy as np
from scipy.spatial import cKDTree
from functools import lru_cache
DX=.04; H=.10; RHO0=1000.; C=22.; NU=.09; G=9.81; DT=.001; WIDTH=2.8; HEIGHT=2.0
STEPS=3400; STRIDE=10
P0=np.array([(x,y) for y in DX*np.arange(1,41) for x in DX*np.arange(1,31)],float)
N=len(P0); COEF=7/(np.pi*H**2)
def W(r):
    q=np.clip(np.asarray(r)/H,0,1)
    return COEF*(1-q)**4*(1+4*q)
def grad(r):
    q=np.clip(np.asarray(r)/H,0,1)
    return -20*COEF*q*(1-q)**3/H
lattice=DX*np.array([(i,j) for i in range(-3,4) for j in range(-3,4)])
M=RHO0/W(np.linalg.norm(lattice,axis=1)).sum()
def forces(p,v):
    pairs=cKDTree(p).query_pairs(H,output_type='ndarray');i,j=pairs.T
    r=p[i]-p[j];d=np.linalg.norm(r,axis=1);w=W(d)
    rho=M*(W(0)+np.bincount(i,w,minlength=N)+np.bincount(j,w,minlength=N))
    pressure=C*C*np.maximum(rho-RHO0,0)
    dr=grad(d)[:,None]*r/np.maximum(d[:,None],1e-12)
    fp=-M*(pressure[i]/rho[i]**2+pressure[j]/rho[j]**2)[:,None]*dr
    fv=2*NU*M*(v[j]-v[i])*((-d*grad(d)/(d*d+.01*H*H))/((rho[i]+rho[j])/2))[:,None]
    a=np.zeros_like(p);a[:,1]=-G
    for k in range(2):a[:,k]+=np.bincount(i,(fp+fv)[:,k],minlength=N)-np.bincount(j,(fp+fv)[:,k],minlength=N)
    return rho,pressure,a
@lru_cache(None)
def simulate():
    p=P0.copy();v=np.zeros_like(p);frames=[]
    for t in range(STEPS+1):
        rho,pressure,a=forces(p,v)
        if t%STRIDE==0:frames.append(np.column_stack((p,v,rho,pressure)).astype(np.float32))
        if t==STEPS:break
        v+=DT*a;p+=DT*v
        for k,lim in enumerate((WIDTH,HEIGHT)):
            lo=p[:,k]<DX/2;hi=p[:,k]>lim-DX/2
            p[lo,k]=DX/2;p[hi,k]=lim-DX/2
            v[lo,k]=np.maximum(v[lo,k],-v[lo,k]*.25);v[hi,k]=np.minimum(v[hi,k],-v[hi,k]*.25)
        assert np.isfinite(p).all() and np.isfinite(v).all()
    a=np.array(frames)
    assert len(a)==STEPS//STRIDE+1 and a.shape[1]==N
    assert a[:,:,0].max()>2.2 and np.max(np.linalg.norm(a[:,:,2:4],axis=2))<25
    return a
def sample(t):
    a=simulate();q=np.clip(t/(DT*STRIDE),0,len(a)-1);i=int(q);j=min(i+1,len(a)-1)
    return a[i]*(1-q+i)+a[j]*(q-i)
@lru_cache(None)
def demo():
    # Choose a compressed interior particle on an exact stored frame.
    frames=simulate();f=frames[45]
    p=f[:,:2].astype(float);v=f[:,2:4].astype(float);rho,pressure,a=forces(p,v)
    interior=(p[:,0]>.15)&(p[:,0]<WIDTH-.15)&(p[:,1]>.15)&(p[:,1]<HEIGHT-.15)
    i=int(np.argmax(np.where(interior,rho,-np.inf)))
    d=np.linalg.norm(p-p[i],axis=1);ix=np.flatnonzero(d<H);ix=ix[np.argsort(d[ix])]
    contribution=M*W(d[ix]);assert abs(contribution.sum()-rho[i])<1e-6
    r=p[i]-p[ix];dr=grad(d[ix])[:,None]*r/np.maximum(d[ix,None],1e-12)
    pressure_a=-M*(pressure[i]/rho[i]**2+pressure[ix]/rho[ix]**2)[:,None]*dr
    return f,i,ix,d,contribution,rho[i],pressure[i],pressure_a,a[i]
