"""One deterministic synthetic drillhole-to-block model. SI units; X east, Y north,
Z elevation, azimuth clockwise from north, dip negative down.
All animated data are calculated here; no proprietary or real project data."""
from pathlib import Path
import csv,json
import numpy as np
from scipy.optimize import brentq,least_squares
from scipy.spatial.distance import cdist
from scipy.ndimage import label
from skimage.measure import marching_cubes
import trimesh

RNG=np.random.default_rng(194)
MD=np.array([0.,45.,90.,145.,200.,240.])
NAMES=[];COLLARS=[];SURVEYS=[];HOLES=[]
GEO=[];ASSAYS=[];CONTACT=[];CONSTRAINT=[];VALUES=[]
LITH=["Cover","Host rock","Intrusion"]
def tangent(az,dip):
    a,b=np.deg2rad([az,dip])
    return np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
def ratio(beta):
    return 1. if abs(beta)<1e-8 else 2*np.tan(beta/2)/beta
class Hole:
    def __init__(self,name,collar,az,dip):
        self.name=name;self.collar=np.asarray(collar,float);self.az=az;self.dip=dip
        self.u=np.array([tangent(a,b) for a,b in zip(az,dip)])
        self.beta=np.arccos(np.clip(np.sum(self.u[:-1]*self.u[1:],axis=1),-1,1))
        self.rf=np.array([ratio(b) for b in self.beta])
        self.delta=np.diff(MD)[:,None]/2*(self.u[:-1]+self.u[1:])*self.rf[:,None]
        self.xyz=np.vstack([self.collar,self.collar+np.cumsum(self.delta,axis=0)])
        self.depth=np.arange(0.,241.)
        self.trace=self.at(self.depth)
    def at(self,depth):
        d=np.asarray(depth,float);flat=d.ravel()
        assert np.min(flat)>=-1e-7 and np.max(flat)<=240+1e-7
        flat=np.clip(flat,0,240)
        j=np.clip(np.searchsorted(MD,flat,side="right")-1,0,len(MD)-2)
        f=(flat-MD[j])/(MD[j+1]-MD[j]);b=self.beta[j];a=b*f
        # Exact integrated spherical interpolation: tangent rotates along circular arc.
        den=np.sin(b);safe=np.abs(b)>1e-7
        uf=np.empty((len(flat),3))
        uf[~safe]=self.u[j[~safe]]
        uf[safe]=(np.sin((1-f[safe])*b[safe])[:,None]*self.u[j[safe]]+
                  np.sin(a[safe])[:,None]*self.u[j[safe]+1])/den[safe,None]
        rf=np.ones_like(a);s=np.abs(a)>1e-8;rf[s]=2*np.tan(a[s]/2)/a[s]
        out=self.xyz[j]+(flat-MD[j])[:,None]/2*(self.u[j]+uf)*rf[:,None]
        return out.reshape(d.shape+(3,))
    def path(self,a,b,step=2.):
        d=np.linspace(a,b,max(2,int(np.ceil((b-a)/step))+1))
        return self.at(d)
def truth(p):
    # Hidden body generates synthetic observations only, never the extracted mesh.
    x,y,z=np.moveaxis(np.asarray(p),-1,0);z=z+112
    u=.9063*x+.4226*y;v=-.4226*x+.9063*y
    return 1-(u/82)**2-(v/59)**2-((z-.18*u)/48)**2
def grade(p):
    x,y,z=p
    return max(.025,1.05+1.5*np.exp(-((x+22)**2+(y-9)**2+(z+114)**2)/2700)
               +.38*np.sin(x/25+y/30)+.28*np.cos(z/21-y/18)+RNG.normal(0,.16))
for i,(x,y) in enumerate([(x,y) for x in np.linspace(-88,88,5) for y in np.linspace(-65,65,5)]):
    name=f"DH{i+1:02d}";collar=np.array([x,y,12+3*np.sin(x/40)*np.cos(y/30)])
    a0=RNG.uniform(0,360);d0=RNG.uniform(-87,-67)
    az=(a0+np.cumsum(np.r_[0,RNG.uniform(-13,13,5)]))%360
    dip=np.clip(d0+np.cumsum(np.r_[0,RNG.uniform(-3.5,3.5,5)]),-89,-59)
    h=Hole(name,collar,az,dip);HOLES.append(h);NAMES.append(name)
    COLLARS.append([name,*collar,240.]);SURVEYS.extend([name,d,a,b] for d,a,b in zip(MD,az,dip))
    assert np.max(np.abs(h.at(MD)-h.xyz))<1e-8
    f=truth(h.trace);roots=[]
    for j in np.flatnonzero(f[1:]*f[:-1]<0):
        roots.append(brentq(lambda d:float(truth(h.at(d))),j,j+1))
    h.roots=np.array(roots);cuts=sorted([0.,16.,240.,*roots])
    for a,b in zip(cuts[:-1],cuts[1:]):
        l="Cover" if (a+b)/2<16 else ("Intrusion" if truth(h.at((a+b)/2))>0 else "Host rock")
        GEO.append((i,a,b,l))
    for d in roots:
        CONTACT.append((i,d,h.at(d)))
        CONSTRAINT.append(h.at(d));VALUES.append(0.)
        for off in [-15.,-7.5,7.5,15.]:
            q=h.at(np.clip(d+off,0,240));CONSTRAINT.append(q)
            VALUES.append(np.sign(truth(q))*min(1.,abs(off)/12.))
    for d in np.arange(25.,240.,22.):
        q=h.at(d)
        if len(roots)==0 or np.min(np.abs(roots-d))>18:
            CONSTRAINT.append(q);VALUES.append(1. if truth(q)>0 else -1.)
    # Irregular contiguous assay intervals across the entire trace.
    a=0.
    while a<240-1e-8:
        b=min(240.,a+float(RNG.choice([2.,3.,4.,6.,7.])))
        q=h.at((a+b)/2)
        g=grade(q) if truth(q)>0 else max(.015,.10+.09*RNG.random()+.12*np.exp(-abs(float(truth(q)))))
        ASSAYS.append((i,a,b,g));a=b
# Correlated synthetic grades, using spherical covariance (not a forced variogram).
# Generate a new deterministic realization on the existing irregular assay supports.
grade_rng=np.random.default_rng(981)
sample_xyz=np.array([HOLES[i].at((a+b)/2) for i,a,b,g in ASSAYS])
ore=np.flatnonzero(truth(sample_xyz)>0)
dist=cdist(sample_xyz[ore],sample_xyz[ore]);u=np.minimum(dist/65.,1.)
cov=.20*(1-1.5*u+.5*u**3)+.012*np.eye(len(ore))
realization=1.8+np.linalg.cholesky(cov+1e-9*np.eye(len(ore)))@grade_rng.standard_normal(len(ore))
for j,g in zip(ore,realization):
    i,a,b,_=ASSAYS[j];ASSAYS[j]=(i,a,b,max(.025,float(g)))
assert len(CONTACT)>=12
FOCUS=max(range(len(HOLES)),key=lambda i:(len(HOLES[i].roots)==2,np.ptp(HOLES[i].roots) if len(HOLES[i].roots)>1 else 0))
H=HOLES[FOCUS]
# Closed exterior boundary constraints, explicitly flagged as modelling assumptions.
LOW=np.array([-154.,-135.,-242.]);HIGH=np.array([154.,135.,34.])
for ax in range(3):
    other=[i for i in range(3) if i!=ax]
    for v in (LOW[ax],HIGH[ax]):
        for a in np.linspace(LOW[other[0]],HIGH[other[0]],4):
            for b in np.linspace(LOW[other[1]],HIGH[other[1]],4):
                q=np.zeros(3);q[ax]=v;q[other]=[a,b]
                CONSTRAINT.append(q);VALUES.append(-1.)
P=np.array(CONSTRAINT);D=np.array(VALUES)
# Remove exact duplicated anchors.
_,ii=np.unique(np.round(P,7),axis=0,return_index=True)
ii=np.sort(ii);P=P[ii];D=D[ii]
NGRID=np.array([40,36,36]);AXES=[np.linspace(a,b,n+1) for a,b,n in zip(LOW,HIGH,NGRID)]
SPACING=(HIGH-LOW)/NGRID
GRID=np.stack(np.meshgrid(*AXES,indexing="ij"),-1)
# Spheroidal covariance, order 3. The practical range is scaled so that
# covariance at r=R matches the order-9 reference (~0.037).
# See Seequent, "The spheroidal family of variograms explained" (2019).
SPH_ORDER=3
XSTAR=1/np.sqrt(SPH_ORDER+1)
MSTAR=(1+XSTAR**2)**(-SPH_ORDER/2)
SLOPE=-SPH_ORDER*XSTAR*(1+XSTAR**2)**(-SPH_ORDER/2-1)
C0=MSTAR-SLOPE*XSTAR
LAMBDA=-SLOPE/C0
C9=(1+1/10)**(-9/2)*(1+9/11)
REFERENCE=(2**(-9/2))/C9
KAPPA=np.sqrt((C0*REFERENCE)**(-2/SPH_ORDER)-1)
assert abs(KAPPA-2.6798340586)<1e-8
def spheroidal(r,R):
    x=KAPPA*np.asarray(r)/R
    return np.where(x<=XSTAR,1-LAMBDA*x,(1+x*x)**(-SPH_ORDER/2)/C0)
def kernel(a,b,ell):
    return spheroidal(cdist(np.atleast_2d(a),np.atleast_2d(b)),ell)
assert abs(spheroidal(0.,1.)-1)<1e-12
assert abs(spheroidal(1.,1.)-REFERENCE)<1e-10
def evaluate(q,ell,w):
    q=np.asarray(q);f=q.reshape(-1,3)
    out=np.concatenate([kernel(f[i:i+1500],P,ell)@w-1 for i in range(0,len(f),1500)])
    return out.reshape(q.shape[:-1])
SMOOTH=1e-5
# Pick the first scale yielding a closed, connected positive voxel component.
# The same scale and coefficients are used for every downstream operation.
for L in (180.,220.,260.,150.,120.,300.,100.,360.,80.):
    K=kernel(P,P,L)
    W=np.linalg.solve(K+SMOOTH*np.eye(len(P)),D+1.)
    F=evaluate(GRID,L,W)
    border=max(F[0].max(),F[-1].max(),F[:,0].max(),F[:,-1].max(),F[:,:,0].max(),F[:,:,-1].max())
    nc=label(F>0)[1]
    if border<0 and nc==1:break
else:raise RuntimeError("Synthetic RBF field not closed and connected at candidate scales")
def field(q):return evaluate(q,L,W)
RES=float(np.max(np.abs(field(P)-D)))
assert RES<.10,(RES,L)
V,FACES,_,_=marching_cubes(F,level=0.,spacing=tuple(SPACING),allow_degenerate=False,method="lewiner")
V=V+LOW
MESH=trimesh.Trimesh(vertices=V,faces=FACES,process=False)
MESH.fix_normals()
assert MESH.is_watertight and MESH.volume>0
V=np.array(MESH.vertices);FACES=np.array(MESH.faces);TRI=V[FACES]
NORMALS=np.array(MESH.face_normals)
# Each triangle lies in its originating grid cell; centroid gives its traversal index.
CELL=np.clip(np.floor((TRI.mean(1)-LOW)/SPACING).astype(int),0,NGRID-1)
CELL_ID=np.ravel_multi_index(CELL.T,tuple(NGRID))
MESH_ORDER=np.argsort(CELL_ID,kind="stable")
TRI=TRI[MESH_ORDER];NORMALS=NORMALS[MESH_ORDER];CELL_ID=CELL_ID[MESH_ORDER]
NCELLS=int(np.prod(NGRID));COUNTS=np.bincount(CELL_ID,minlength=NCELLS)
PREFIX=np.r_[0,np.cumsum(COUNTS)]
ACTIVE=np.flatnonzero(COUNTS);FIRST=int(ACTIVE[0])
CUBE=np.array([(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)])
EDGES=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
# Clip the 1 m curved-hole polyline to the actual extracted triangle mesh.
RUNS=[];CLIPPED=[];COMP=[]
for i,h in enumerate(HOLES):
    a=h.trace[:-1];seg=h.trace[1:]-a;length=np.linalg.norm(seg,axis=1);u=seg/length[:,None]
    loc,ray,_=MESH.ray.intersects_location(a,u,multiple_hits=True)
    # Trimesh can return shape (0,) instead of (0,3) for no hits.
    # Keep empty results valid and still classify the interval midpoint.
    loc=np.asarray(loc,dtype=float).reshape(-1,3)
    ray=np.asarray(ray,dtype=np.intp).reshape(-1)
    assert len(loc)==len(ray)
    dist=np.sum((loc-a[ray])*u[ray],axis=1)
    keep=(dist>=-1e-7)&(dist<=length[ray]+1e-7)
    depths=ray[keep]+dist[keep]/length[ray[keep]]
    bounds=np.unique(np.round(np.clip(np.r_[0.,depths,240.],0,240),6))
    mids=(bounds[:-1]+bounds[1:])/2
    inside=MESH.contains(h.at(mids))
    runs=[(float(l),float(r)) for l,r,ok in zip(bounds[:-1],bounds[1:],inside) if ok and r-l>1e-5]
    print(f'{h.name}: {len(depths)} segment intersections; {len(runs)} inside runs',flush=True)
    records=[(a,b,g) for j,a,b,g in ASSAYS if j==i]
    for lo,hi in runs:
        RUNS.append((i,lo,hi))
        for a,b,g in records:
            u,v=max(a,lo),min(b,hi)
            if v-u>1e-7:CLIPPED.append((i,u,v,g))
        edges=np.r_[np.arange(lo,hi,5.),hi]
        for u,v in zip(edges[:-1],edges[1:]):
            if v-u<1e-7:continue
            lens=np.array([max(0.,min(b,v)-max(a,u)) for a,b,g in records])
            assert abs(lens.sum()-(v-u))<1e-6
            gg=np.array([g for a,b,g in records]);value=float(lens@gg/lens.sum())
            COMP.append((i,float(u),float(v),value,h.at((u+v)/2)))
assert len(COMP)>=50
CP=np.array([r[4] for r in COMP]);CG=np.array([r[3] for r in COMP]);CH=np.array([r[0] for r in COMP])
assert MESH.contains(CP).all()
assert abs(sum(b-a for _,a,b in RUNS)-sum(b-a for _,a,b,_ in CLIPPED))<1e-5
assert abs(sum(b-a for _,a,b in RUNS)-sum(b-a for _,a,b,_,_ in COMP))<1e-5
# Demonstration variogram uses equal-length 5 m composites only, preserving residuals
# in the export but excluding them from variography and kriging.
GOOD=np.array([abs(r[2]-r[1]-5.)<1e-5 for r in COMP])
EP=CP[GOOD];EG=CG[GOOD];EH=CH[GOOD]
assert len(EG)>=40
PA,PB=np.triu_indices(len(EG),1);DIST=np.linalg.norm(EP[PA]-EP[PB],axis=1)
DIFF=.5*(EG[PA]-EG[PB])**2
BIN_WIDTH=12.;NBINS=10;BINS=np.floor(DIST/BIN_WIDTH).astype(int)
keep=BINS<NBINS
PA,PB,DIST,DIFF,BINS=[a[keep] for a in (PA,PB,DIST,DIFF,BINS)]
pair_order=np.lexsort((DIST,BINS))
PA,PB,DIST,DIFF,BINS=[a[pair_order] for a in (PA,PB,DIST,DIFF,BINS)]
PAIR_COUNT=np.bincount(BINS,minlength=NBINS)
LAG=np.divide(np.bincount(BINS,weights=DIST,minlength=NBINS),PAIR_COUNT,out=np.zeros(NBINS),where=PAIR_COUNT>0)
EXP=np.divide(np.bincount(BINS,weights=DIFF,minlength=NBINS),PAIR_COUNT,out=np.zeros(NBINS),where=PAIR_COUNT>0)
OKB=PAIR_COUNT>=8
def gamma(h,p):
    nug,part,rng=p;h=np.asarray(h,float);q=np.minimum(h/rng,1.)
    return np.where(h<=1e-9,0.,nug+part*(1.5*q-.5*q**3))
variance=max(float(np.var(EG,ddof=1)),.01)
fit=least_squares(lambda p:np.sqrt(PAIR_COUNT[OKB]/PAIR_COUNT[OKB].max())*(gamma(LAG[OKB],p)-EXP[OKB]),
                  [.15*variance,.85*variance,65.],
                  bounds=([.0001,.0001,12.],[variance*3,variance*5,240.]))
VP=fit.x
# Parent blocks selected by centroid containment, with 2x2x2 regular block support.
BS=14.;lo=np.floor(V.min(0)/BS)*BS;hi=np.ceil(V.max(0)/BS)*BS
g=[np.arange(a+BS/2,b,BS) for a,b in zip(lo,hi)]
CAND=np.stack(np.meshgrid(*g,indexing="ij"),-1).reshape(-1,3)
IN=MESH.contains(CAND);BC=CAND[IN]
assert len(BC)>30
OFF=(CUBE-.5)*BS/2 # 8 equal-volume discretization points, +/- BS/4
BGR=[];BVAR=[];SYSTEMS=[]
selfgamma=float(gamma(cdist(OFF,OFF),VP).mean())
for center in BC:
    distance=np.linalg.norm(EP-center,axis=1);near=[];per={}
    for j in np.argsort(distance):
        hole=int(EH[j])
        if per.get(hole,0)>=3:continue
        near.append(int(j));per[hole]=per.get(hole,0)+1
        if len(near)==12:break
    ix=np.array(near);q=EP[ix];d=EG[ix];n=len(ix)
    mat=np.ones((n+1,n+1));mat[:n,:n]=gamma(cdist(q,q),VP);mat[n,n]=0
    rhs=np.r_[gamma(cdist(q,center+OFF),VP).mean(1),1.]
    sol=np.linalg.solve(mat,rhs);w=sol[:-1];mu=sol[-1]
    est=float(w@d);var=float(w@rhs[:-1]+mu-selfgamma)
    assert abs(w.sum()-1)<1e-7 and var>=-1e-6
    BGR.append(est);BVAR.append(max(0.,var));SYSTEMS.append((ix,mat,rhs,sol))
BGR=np.array(BGR);BVAR=np.array(BVAR)
TARGET=int(np.argmin(np.linalg.norm(BC-BC.mean(0),axis=1)))
# Pick an intrusion run with meaningful original assays for the compositing close-up.
DEMO_RUN=max(RUNS,key=lambda r:r[2]-r[1])
DEMO_I,DEMO_LO,DEMO_HI=DEMO_RUN
Q=BC[TARGET];TERMS=kernel(Q,P,L).ravel()*W
PARTIAL=np.r_[-1.,-1.+np.cumsum(TERMS)]
assert abs(PARTIAL[-1]-field(Q))<1e-8
GRADE_MIN=0.;GRADE_MAX=max(float(np.percentile(EG,98)),float(np.percentile(BGR,98)),1.)
def export(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open("w",newline="") as f:
            w=csv.writer(f);w.writerow(header);w.writerows(rows)
    write("collar.csv",["HoleID","X","Y","Z","MaxDepth"],COLLARS)
    write("survey.csv",["HoleID","Depth","Azimuth","Dip"],SURVEYS)
    write("geology.csv",["HoleID","From","To","Lithology"],[(NAMES[i],a,b,l) for i,a,b,l in GEO])
    write("assay.csv",["HoleID","From","To","Au_gpt"],[(NAMES[i],a,b,g) for i,a,b,g in ASSAYS])
    write("desurveyed_path.csv",["HoleID","MD","X","Y","Z"],[(h.name,d,*p) for h in HOLES for d,p in zip(h.depth,h.trace)])
    write("contacts.csv",["HoleID","MD","X","Y","Z"],[(NAMES[i],d,*p) for i,d,p in CONTACT])
    write("rbf_constraints.csv",["X","Y","Z","Target","Fitted","Weight"],[(*p,d,f,w) for p,d,f,w in zip(P,D,field(P),W)])
    write("mesh_clipped_assays.csv",["HoleID","From","To","Au_gpt"],[(NAMES[i],a,b,g) for i,a,b,g in CLIPPED])
    write("composites.csv",["HoleID","From","To","Length","Au_gpt","X","Y","Z","Used"],[(NAMES[i],a,b,b-a,g,*p,int(ok)) for (i,a,b,g,p),ok in zip(COMP,GOOD)])
    write("variogram.csv",["LagMean_m","Pairs","Gamma_gpt2","Model"],zip(LAG,PAIR_COUNT,EXP,gamma(LAG,VP)))
    write("block_model.csv",["X","Y","Z","DX","DY","DZ","Au_gpt","KrigingVariance"],[(*q,BS,BS,BS,g,v) for q,g,v in zip(BC,BGR,BVAR)])
    MESH.export(out/"intrusion.obj")
    np.savez_compressed(out/"field.npz",field=F,origin=LOW,spacing=SPACING,weights=W,sites=P,scale=L,smoothing=SMOOTH,kernel="spheroidal",order=SPH_ORDER)
    summary=dict(holes=len(HOLES),survey_rows=len(SURVEYS),geology_rows=len(GEO),assay_rows=len(ASSAYS),contact_count=len(CONTACT),constraints=len(P),kernel="spheroidal",spheroidal_order=SPH_ORDER,practical_range_m=L,regularization=SMOOTH,max_fit_residual=RES,mesh_triangles=len(TRI),mesh_watertight=bool(MESH.is_watertight),mesh_volume_m3=float(MESH.volume),composites=len(COMP),full_length_composites=int(GOOD.sum()),composite_length_m=5.,residuals_excluded=int((~GOOD).sum()),variogram_nugget=float(VP[0]),variogram_partial_sill=float(VP[1]),variogram_range_m=float(VP[2]),blocks=len(BC),block_size_m=BS,block_support_nodes=8,mean_estimated_grade=float(BGR.mean()),negative_estimates=int((BGR<0).sum()),synthetic=True,block_selection="centroid inside; full parent block support; no subblocking")
    (out/"model_summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":
    import sys
    export(sys.argv[1] if len(sys.argv)>1 else "output/data")
