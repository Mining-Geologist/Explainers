"""Data-driven 2D (unit-depth) and 3D weakly compressible SPH teaching solver."""
from pathlib import Path
from functools import lru_cache
import tempfile,hashlib,os
import numpy as np
from scipy.spatial import cKDTree
RHO0=1000.;G=9.81
# dimension, spacing, support radius, numerical sound speed, viscosity, step, end, box, count
CFG={
"base":(2,.04,.10,22.,.09,.001,4.,(2.8,2.),(30,40)),
"low":(2,.04,.10,22.,.015,.001,4.,(2.8,2.),(30,40)),
"high":(2,.04,.10,22.,.32,.001,4.,(2.8,2.),(30,40)),
"soft":(2,.04,.10,14.,.09,.001,4.,(2.8,2.),(30,40)),
"stiff":(2,.04,.10,34.,.09,.001,4.,(2.8,2.),(30,40)),
"3d":(3,.065,.1625,22.,.09,.001,3.6,(2.8,1.4,1.8),(18,9,19))}
def kernel(r,H,dim=2,derivative=False):
    q=np.clip(np.asarray(r)/H,0,1)
    a=7/(np.pi*H**2) if dim==2 else 21/(2*np.pi*H**3)
    return -20*a*q*(1-q)**3/H if derivative else a*(1-q)**4*(1+4*q)
@lru_cache(None)
def setup(key):
    dim,dx,H,c,nu,dt,end,box,counts=CFG[key]
    p=np.stack(np.meshgrid(*[dx*np.arange(1,n+1) for n in counts],indexing="ij"),-1).reshape(-1,dim)
    s=int(np.ceil(H/dx));l=dx*np.stack(np.meshgrid(*[np.arange(-s,s+1)]*dim,indexing="ij"),-1).reshape(-1,dim)
    return p,RHO0/kernel(np.linalg.norm(l,axis=1),H,dim).sum()
def forces(p,v,key,detail=False):
    dim,dx,H,c,nu,dt,end,box,counts=CFG[key];m=setup(key)[1];n=len(p)
    i,j=cKDTree(p).query_pairs(H,output_type="ndarray").T
    r=p[i]-p[j];d=np.linalg.norm(r,axis=1);w=kernel(d,H,dim)
    rho=m*(kernel(0,H,dim)+np.bincount(i,w,minlength=n)+np.bincount(j,w,minlength=n))
    press=c*c*np.maximum(rho-RHO0,0)
    g=kernel(d,H,dim,True);dr=g[:,None]*r/np.maximum(d[:,None],1e-12)
    ap=-m*(press[i]/rho[i]**2+press[j]/rho[j]**2)[:,None]*dr
    coef=2*nu*m*(-d*g)/(d*d+.01*H*H)/((rho[i]+rho[j])/2)
    av=coef[:,None]*(v[j]-v[i])
    a=np.zeros_like(p);a[:,-1]=-G
    for k in range(dim):a[:,k]+=np.bincount(i,(ap+av)[:,k],minlength=n)-np.bincount(j,(ap+av)[:,k],minlength=n)
    if detail:
        assert np.linalg.norm(a.sum(0)+np.eye(dim)[-1]*G*n)<1e-7*n
        assert np.sum(av*(v[i]-v[j]))<=1e-7
        return rho,press,a,i,j,ap,av
    return rho,press,a
CACHE=Path(tempfile.gettempdir())/("sph-masterclass-"+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:14]);CACHE.mkdir(exist_ok=True)
@lru_cache(maxsize=8)
def simulate(key="base"):
    p=setup(key)[0].copy();dim,dx,H,c,nu,dt,end,box,counts=CFG[key];path=CACHE/(key+".npy")
    if path.exists():return np.load(path,mmap_mode="r")
    v=np.zeros_like(p);frames=[];steps=round(end/dt)
    for k in range(steps+1):
        rho,press,a=forces(p,v,key)
        if k%10==0:frames.append(np.column_stack([p,v,rho,press]).astype(np.float32))
        if k==steps:break
        v+=dt*a;p+=dt*v
        for j,lim in enumerate(box):
            lo=p[:,j]<dx/2;hi=p[:,j]>lim-dx/2
            p[lo,j]=dx/2;p[hi,j]=lim-dx/2
            v[lo,j]=np.maximum(v[lo,j],-v[lo,j]*.25);v[hi,j]=np.minimum(v[hi,j],-v[hi,j]*.25)
        if k%100==0:
            assert np.isfinite(p).all() and np.isfinite(v).all()
            assert np.linalg.norm(v,axis=1).max()<40,(key,k,"unstable speed")
    a=np.array(frames);assert np.isfinite(a).all() and len(a)==steps//10+1
    assert a[:,:,0].max()>2.,(key,"front failed")
    tmp=path.with_name(path.stem+"-"+str(os.getpid())+".npy");np.save(tmp,a);os.replace(tmp,path)
    print("SPH validated",key,a.shape,flush=True)
    return np.load(path,mmap_mode="r")
def sample(t,key="base"):
    a=simulate(key);q=np.clip(t/(CFG[key][5]*10),0,len(a)-1);i=int(q);j=min(i+1,len(a)-1)
    return a[i]*(1-q+i)+a[j]*(q-i)
@lru_cache(None)
def demo():
    f=np.array(simulate("base")[45],float);p=f[:,:2];v=f[:,2:4];m=setup("base")[1];H=.10
    rho,press,a,ii,jj,ap,av=forces(p,v,"base",True)
    interior=(p[:,0]>.17)&(p[:,0]<2.63)&(p[:,1]>.17)&(p[:,1]<1.83)
    i=int(np.argmax(np.where(interior,rho,-np.inf)))
    d0=np.linalg.norm(p-p[i],axis=1);ids=np.flatnonzero(d0<H);ids=ids[np.argsort(d0[ids])]
    r=p[i]-p[ids];d=d0[ids];g=kernel(d,H,derivative=True);dr=g[:,None]*r/np.maximum(d[:,None],1e-12)
    dp=-m*(press[i]/rho[i]**2+press[ids]/rho[ids]**2)[:,None]*dr
    dv=(2*CFG["base"][4]*m*(-d*g)/(d*d+.01*H*H)/((rho[i]+rho[ids])/2))[:,None]*(v[ids]-v[i])
    terms=m*kernel(d,H)
    assert np.isclose(terms.sum(),rho[i]) and np.allclose(dp.sum(0)+dv.sum(0)+[0,-G],a[i])
    return dict(f=f,i=i,ids=ids,d=d,terms=terms,rho=rho,pressure=press,dp=dp,dv=dv,a=a[i],m=m)
@lru_cache(None)
def metrics(key):
    a=simulate(key);dim=CFG[key][0];m=setup(key)[1];sp=np.linalg.norm(a[:,:,dim:2*dim],axis=2)
    return np.arange(len(a))*CFG[key][5]*10,.5*m*(sp**2).sum(1),np.maximum(a[:,:,2*dim]/RHO0-1,0).max(1)
