"""Conditional Gaussian point simulation on one synthetic horizontal section."""
from pathlib import Path
import json,csv
import numpy as np
from scipy.special import ndtri,ndtr
from scipy.spatial.distance import cdist
from scipy.linalg import solve_triangular
from scipy.ndimage import label
X,Y=np.meshgrid(np.arange(0,241,10),np.arange(0,161,10))
grid=np.column_stack((X.ravel(),Y.ravel())).astype(float)
data=np.array([[40,80],[80,80],[10,10],[40,20],[80,10],[120,20],[150,20],[180,10],[220,10],[230,40],[150,60],[180,70],[220,80],[140,90],[170,110],[220,130],[180,150],[120,150],[80,150],[20,140]],float)
a,b,q,p=np.array([[40,80],[80,80],[60,80],[60,90]],float)
def ids(xy):return (xy[...,1]//10*25+xy[...,0]//10).astype(int)
fixed=ids(data);Q,P=ids(np.array([q,p]))
uns=np.setdiff1d(np.arange(len(grid)),fixed)
grades=np.array([.08,.12,.15,.21,.25,.31,.39,.44,.53,.62,.75,.89,1.06,1.24,1.52,1.86,2.15,2.65,3.40,5.80])
prob=(np.arange(20)+.5)/20
scores=ndtri(prob)
def cov(h,r):
    u=np.minimum(h/r,1.)
    return 1-1.5*u+.5*u**3
I,J=np.triu_indices(len(data),1)
dist=cdist(data,data)[I,J]
bins=(dist+5).astype(int)//10
lag=np.unique(bins[dist<105]);n=np.array([sum(bins==k) for k in lag])
sep=np.array([dist[bins==k].mean() for k in lag])
radii=np.arange(30,91,10)
models=1-cov(sep[None,:],radii[:,None])
# Designed observations, fixed before simulation. All ranks are recomputed from grades.
obs=grades[[16,18,2,10,7,14,8,13,5,1,3,0,12,6,17,4,15,11,19,9]]
rank=obs.argsort().argsort()+1
z=scores[rank-1]
sq=.5*(z[I]-z[J])**2
gam=np.array([sq[bins==k].mean() for k in lag])
err=((gam-models)**2@n)/n.sum()
R=float(radii[err.argmin()])
assert R==50 and np.all(cdist(np.stack([a,b,q,p]),data[2:])>=R)
def back(v):
    v=np.asarray(v)
    return np.where(v<scores[0],grades[0]*ndtr(v)/prob[0],np.where(v>scores[-1],grades[-1]+1.2*(v-scores[-1]),np.interp(v,scores,grades)))
K=cov(cdist(grid,grid),R)
D=K[np.ix_(fixed,fixed)]
# Global Gaussian conditioning on all observations, noiseless and coincident.
H=np.linalg.solve(D,K[fixed]).T
mu=H@z;S=K-H@K[fixed];S=(S+S.T)/2
var=np.maximum(0,np.diag(S))
assert np.allclose(mu[fixed],z) and np.allclose(var[fixed],0)
def one(seed):
    r=np.random.default_rng(seed)
    path=np.r_[Q,P,r.permutation(np.setdiff1d(uns,[Q,P]))]
    u=r.uniform(size=len(path));eps=ndtri(u)
    # Row i of this lower triangle depends only on earlier innovations.
    L=np.linalg.cholesky(S[np.ix_(path,path)])
    sim=mu.copy();sim[fixed]=z
    sim[path]+=L@eps
    sd=np.diag(L);m=sim[path]-sd*eps
    return path,u,eps,m,sd,sim
def direct(path,sim,i):
    idx=np.r_[fixed,path[:i]];t=path[i]
    w=np.linalg.solve(K[np.ix_(idx,idx)],K[t,idx])
    return w@sim[idx],np.sqrt(1-w@K[idx,t])
def connected(g):
    tags=label(g.reshape(X.shape)>=2)[0].ravel()
    return tags[fixed[0]]==tags[fixed[1]]!=0
seeds=np.arange(100,300)
def run():
    paths,us,eps,means,sds,sim=map(np.stack,zip(*(one(x) for x in seeds)))
    g=back(sim)
    assert np.isfinite(g).all() and np.all(g[:,fixed]==obs)
    assert np.allclose(means+sds*eps,np.take_along_axis(sim,paths,axis=1))
    assert np.all(np.sort(paths,axis=1)==uns) and (sds>0).all()
    # Independent sequential solves, including the final (404 earlier nodes) step.
    for j in (0,2,199):
        for k in [0,1,2,7,25,75,200,404]:
            assert np.allclose(direct(paths[j],sim[j],k),[means[j,k],sds[j,k]],atol=1e-10,rtol=0)
    for k in range(405):
        assert np.allclose(direct(paths[2],sim[2],k),[means[2,k],sds[2,k]],atol=1e-10,rtol=0)
    assert connected(g[2]) and not connected(g[0])
    return paths,us,eps,means,sds,sim,g
def export(out):
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    paths,us,eps,means,sds,sim,g=run()
    def write(name,h,rows):
        with (out/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
    write('samples','ID x_m y_m gold_gpt rank midpoint normal_score',[(chr(65+i),*xy,obs[i],rank[i],prob[rank[i]-1],z[i]) for i,xy in enumerate(data)])
    write('pairs','ID1 ID2 h_m half_squared_difference lag_center_m used',[(chr(65+i),chr(65+j),h,v,k*10,int(h<105)) for i,j,h,v,k in zip(I,J,dist,sq,bins)])
    write('experimental','lower_inclusive upper_exclusive count mean_h_m gamma fitted',zip(10*lag-5,10*lag+5,n,sep,gam,1-cov(sep,R)))
    write('fit','range_m pair_weighted_MSE',zip(radii,err))
    write('seed102','step index0 x_m y_m uniform epsilon mean sd score gold_gpt',[(k+1,t,*grid[t],us[2,k],eps[2,k],means[2,k],sds[2,k],sim[2,t],g[2,t]) for k,t in enumerate(paths[2])])
    write('ensemble','index0 x_m y_m mean_score_exact var_score_exact mean_grade_gpt count_ge_2 probability_ge_2',[(k,*xy,mu[k],var[k],g[:,k].mean(),sum(g[:,k]>=2),np.mean(g[:,k]>=2)) for k,xy in enumerate(grid)])
    write('outcomes','seed connected_four_neighbors_ge_2 Q_gpt P_gpt',[(seed,int(connected(r)),r[Q],r[P]) for seed,r in zip(seeds,g)])
    np.savez_compressed(out/'all.npz',seeds=seeds,paths=paths,uniform=us,eps=eps,means=means,sds=sds,scores=sim,gold=g,xy=grid,covariance=K)
    print('connected',sum(map(connected,g)),'Q passes',sum(g[:,Q]>=2),'mean Q',g[:,Q].mean(),'inverse mean',back(mu[Q]),'P passes',sum(g[:,P]>=2))
    print('z Q ensemble',sim[:,Q].mean(),sim[:,Q].var(ddof=1),'Q & P cov',np.cov(sim[:,Q],sim[:,P])[0,1])
    print('second',cov(np.sqrt(500),50),S[P,Q]/var[Q],(sim[2,Q]-scores[-2])/(scores[-1]-scores[-2]))
    print('first 5',paths[2,:5], 'bin total',sq[bins==3].sum(),'n',n.sum())
if __name__=='__main__':
    import sys
    export(sys.argv[1] if len(sys.argv)>1 else 'data')
