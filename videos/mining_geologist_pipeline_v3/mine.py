"""Cover/host volumes, swath validation, maximum-closure pit and mining order.
All results are calculated from the synthetic model, not manually drawn."""
import numpy as np
import networkx as nx
from scipy.spatial.distance import cdist
from pathlib import Path
import csv,json
import trimesh
import model as m

def topo(x,y):return 12+3*np.sin(x/40)*np.cos(y/30)
COVER_CONTACT=np.array([m.HOLES[i].at(b) for i,a,b,l in m.GEO if l=="Cover"])
assert len(COVER_CONTACT)==len(m.HOLES)
COLL=np.array([h.collar for h in m.HOLES])
assert np.allclose(topo(*COLL[:,:2].T),COLL[:,2])
CK=m.kernel(COVER_CONTACT[:,:2],COVER_CONTACT[:,:2],m.L)
BASE=float(COVER_CONTACT[:,2].mean())
CW=np.linalg.solve(CK+1e-5*np.eye(len(CK)),COVER_CONTACT[:,2]-BASE)
def cover(xy):
    xy=np.asarray(xy);return (m.kernel(xy.reshape(-1,2),COVER_CONTACT[:,:2],m.L)@CW+BASE).reshape(xy.shape[:-1])
GX=np.linspace(-154,154,31);GY=np.linspace(-135,135,29)
GX=np.unique(np.r_[GX,COLL[:,0]]);GY=np.unique(np.r_[GY,COLL[:,1]])
XY=np.stack(np.meshgrid(GX,GY,indexing="ij"),-1)
TOP=np.dstack([XY,topo(XY[:,:,0],XY[:,:,1])])
BOT=np.dstack([XY,cover(XY)])
assert np.all(TOP[:,:,2]>BOT[:,:,2])
def surface_quads(g):
    return np.stack([g[:-1,:-1],g[1:,:-1],g[1:,1:],g[:-1,1:]],2).reshape(-1,4,3)
def slab(top,bottom):
    a=surface_quads(top);b=surface_quads(bottom)[:,[0,3,2,1]]
    sides=[]
    for i,j in [(0,0),(-1,-1)]:
        p=top[i];q=bottom[j]
        sides.extend(np.stack([p[:-1],p[1:],q[1:],q[:-1]],1))
        p=top[:,i];q=bottom[:,j]
        sides.extend(np.stack([p[:-1],p[1:],q[1:],q[:-1]],1))
    return np.concatenate([a,b,np.array(sides)])
COVER=slab(TOP,BOT)
FLOOR=BOT.copy();FLOOR[:,:,2]=m.LOW[2]
HOST=slab(BOT,FLOOR)
def solid_export(quads,path):
    t=quads[:,[0,1,2,0,2,3],:].reshape(-1,3,3)
    mesh=trimesh.Trimesh(vertices=t.reshape(-1,3),faces=np.arange(t.size//3).reshape(-1,3),process=True)
    mesh.fix_normals()
    assert mesh.is_watertight and mesh.volume>0
    mesh.export(path)
    return float(mesh.volume)
SWATH=[]; BIN_IDS=[]
for axis in range(3):
    lo=min(m.EP[:,axis].min(),m.BC[:,axis].min());hi=max(m.EP[:,axis].max(),m.BC[:,axis].max())
    bins=np.linspace(lo-1e-7,hi+1e-7,13);a=np.digitize(m.EP[:,axis],bins)-1;b=np.digitize(m.BC[:,axis],bins)-1
    BIN_IDS.append((a,b))
    rows=[]
    for i in range(12):
        u=m.EG[a==i];v=m.BGR[b==i]
        rows.append(((bins[i]+bins[i+1])/2,len(u),u.mean() if len(u) else np.nan,len(v),v.mean() if len(v) else np.nan))
    SWATH.append(np.array(rows))
# Fixed illustrative economic parameters; blocks share the ore estimation grid origin/size.
BS=m.BS;DENSITY=2.7;RECOVERY=.90;PRICE=85.;MINE=3.;PROCESS=15.;TONNES=BS**3*DENSITY
# Each block is indexed by its integer grid coordinates; top elevation is approximated
# by the highest full parent-block bench with center below the analytic topography.
def key(p):return tuple(np.floor(np.asarray(p)/BS+1e-8).astype(int))
def center(k):return (np.asarray(k)+.5)*BS
ORE={key(p):float(g) for p,g in zip(m.BC,m.BGR)}
def top_index(i,j):
    x,y=(np.array([i,j])+.5)*BS
    return int(np.floor(topo(x,y)/BS-.5))
def eligible(k):return k[2]<=top_index(k[0],k[1])
def prec(k):
    i,j,z=k
    return [(i+di,j+dj,z+1) for di,dj in ((0,0),(1,0),(-1,0),(0,1),(0,-1)) if eligible((i+di,j+dj,z+1))]
def value(k):
    grade=ORE.get(k,0.)
    return TONNES*(max(0.,grade*RECOVERY*PRICE-PROCESS)-MINE)
# Include every profitable ore block and its complete upward prerequisite closure.
# Negative blocks outside this graph can never improve the objective.
positive=[k for k in ORE if eligible(k) and value(k)>0]
nodes=set(positive);stack=list(positive)
while stack:
    k=stack.pop()
    for p in prec(k):
        if p not in nodes:nodes.add(p);stack.append(p)
assert len(nodes)>len(positive)>0
graph=nx.DiGraph();source="S";sink="T";graph.add_nodes_from([source,sink])
cap=sum(max(0.,value(k)) for k in nodes)+1
for k in sorted(nodes):
    val=value(k)
    if val>0:graph.add_edge(source,k,capacity=val)
    else:graph.add_edge(k,sink,capacity=-val)
    for p in prec(k):graph.add_edge(k,p,capacity=cap)
cut,(reachable,other)=nx.minimum_cut(graph,source,sink,flow_func=nx.algorithms.flow.preflow_push)
pit=set(reachable)-{source}
assert pit and all(p in pit for k in pit for p in prec(k))
assert abs(sum(value(k) for k in pit)-(cap-1-cut))<1e-3
# Bench-down extraction, center-first within each bench. This is a feasible
# precedence order, not a time/capacity/haulage-constrained production schedule.
ORDER=sorted(pit,key=lambda k:(-k[2],(k[0]+.5)**2+(k[1]+.5)**2,k[0],k[1]))
rank={k:i for i,k in enumerate(ORDER)}
assert all(rank[p]<rank[k] for k in ORDER for p in prec(k))
PIT=np.array([center(k) for k in ORDER]);PG=np.array([ORE.get(k,0.) for k in ORDER])
ISORE=np.array([k in ORE and ORE[k]*RECOVERY*PRICE>PROCESS for k in ORDER])
PVAL=np.array([value(k) for k in ORDER]);CUMVAL=np.r_[0,np.cumsum(PVAL)]
CUMORE=np.r_[0,np.cumsum(ISORE)]*TONNES
CUMWASTE=np.r_[0,np.cumsum(~ISORE)]*TONNES
CUMMETAL=np.r_[0,np.cumsum(np.where(ISORE,PG*TONNES,0.))]
RECOVERED=CUMMETAL*RECOVERY
N=len(PIT)
# Visible mine surface: bench column floors and walls, joined to unmined
# topography. Use exact topography at shared horizontal corner coordinates.
PLO=np.min(np.array(ORDER)[:,:2],axis=0)-3
PHI=np.max(np.array(ORDER)[:,:2],axis=0)+4
COLS=[(i,j) for i in range(PLO[0],PHI[0]) for j in range(PLO[1],PHI[1])]
COLINDEX={q:i for i,q in enumerate(COLS)}
TOPZ=np.array([topo((i+.5)*BS,(j+.5)*BS) for i,j in COLS])
CORN=np.array([[[i*BS,j*BS],[(i+1)*BS,j*BS],[(i+1)*BS,(j+1)*BS],[i*BS,(j+1)*BS]] for i,j in COLS])
TOPOQUADS=np.dstack([CORN,topo(CORN[:,:,0],CORN[:,:,1])])
# Keep a table of minimum mined elevation per column for efficient frame evaluation.
from functools import lru_cache
CID=np.array([COLINDEX[k[:2]] for k in ORDER])
ZMIN=np.array([k[2]*BS for k in ORDER])
@lru_cache(maxsize=128)
def pit_surface(n):
    n=int(n);z=np.full(len(COLS),np.inf)
    np.minimum.at(z,CID[:n],ZMIN[:n])
    active=np.isfinite(z)
    q=TOPOQUADS.copy();q[active,:,2]=z[active,None]
    walls=[];colors=[]
    for idx,(i,j) in enumerate(COLS):
        if not active[idx]:continue
        for edge,nb in enumerate(((i,j-1),(i+1,j),(i,j+1),(i-1,j))):
            k=COLINDEX.get(nb)
            if k is None:continue
            a,b=edge,(edge+1)%4
            up=q[k,[(edge+2)%4,(edge+3)%4],2]
            # Neighbor vertices reversed relative to our edge.
            # (edge+2, edge+3) already runs in the local edge direction.
            if max(up)<=z[idx]+1e-7:continue
            p=q[idx,[a,b]].copy();r=p.copy();r[:,2]=np.maximum(up,z[idx])
            walls.append([p[0],p[1],r[1],r[0]])
    return q,active,np.asarray(walls).reshape(-1,4,3)
FULL=[(i,j,k) for i,j in COLS for k in range(min(t[2] for t in ORDER),top_index(i,j)+1)]
assert nodes.issubset(FULL)
assert all(value(k)<=0 for k in set(FULL)-nodes)
assert np.allclose([center(key(q)) for q in m.BC],m.BC)
assert np.all(m.V[:,2]<cover(m.V[:,:2]))
assert abs(sum((b-a)*g for i,a,b,g in m.CLIPPED)-sum((b-a)*g for i,a,b,g,p in m.COMP))<1e-5
assert abs(RECOVERED[-1]*PRICE-CUMORE[-1]*PROCESS-N*TONNES*MINE-CUMVAL[-1])<.001
def export(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    m.export(out)
    cv=solid_export(COVER,out/"cover.obj");hv=solid_export(HOST,out/"host_rock_pre_intrusion.obj")
    def write(name,header,rows):
        with (out/name).open("w",newline="") as f:
            w=csv.writer(f);w.writerow(header);w.writerows(rows)
    write("topography.csv",["X","Y","Z"],TOP.reshape(-1,3))
    write("cover_contacts.csv",["X","Y","Z"],COVER_CONTACT)
    write("cover_surface.csv",["X","Y","Z"],BOT.reshape(-1,3))
    write("swaths.csv",["Axis","Coordinate","CompositeCount","CompositeMean","BlockCount","BlockMean"],[(a,*r) for a,rows in zip("XYZ",SWATH) for r in rows])
    write("pit_mining_sequence.csv",["Order","X","Y","Z","Au_gpt","Ore","Tonnes","Value_CAD"],[(i+1,*p,g,int(o),TONNES,v) for i,(p,g,o,v) in enumerate(zip(PIT,PG,ISORE,PVAL))])
    write("optimization_candidates.csv",["X","Y","Z","Au_gpt","Value_CAD","InPit"],[(*center(k),ORE.get(k,0.),value(k),int(k in pit)) for k in sorted(nodes)])
    write("cumulative.csv",["Count","Ore_t","Waste_t","Contained_g","Recovered_g","Net_CAD"],zip(range(N+1),CUMORE,CUMWASTE,CUMMETAL,RECOVERED,CUMVAL))
    write("precedence.csv",["BlockOrder","PrerequisiteOrder"],[(rank[k]+1,rank[p]+1) for k in ORDER for p in prec(k)])
    write("surrounding_grid.csv",["X","Y","Z","CAD","Selected"],[(*center(k),value(k),int(k in pit)) for k in FULL])
    q,a,w=pit_surface(N);faces=np.concatenate([q,w]);t=faces[:,[0,1,2,0,2,3],:].reshape(-1,3,3)
    trimesh.Trimesh(vertices=t.reshape(-1,3),faces=np.arange(t.size//3).reshape(-1,3),process=True).export(out/"pit_topography.obj")
    info=dict(recovered_gold_kg=RECOVERED[-1]/1000,grid_count=len(FULL),cover_volume_m3=cv,host_pre_intrusion_volume_m3=hv,pit_blocks=N,ore_blocks=int(ISORE.sum()),waste_blocks=int((~ISORE).sum()),undiscounted_value_CAD=float(PVAL.sum()),ore_tonnes=float(CUMORE[-1]),waste_tonnes=float(CUMWASTE[-1]),strip_ratio=float(CUMWASTE[-1]/CUMORE[-1]),price_CAD_per_g=PRICE,recovery=RECOVERY,mining_CAD_per_t=MINE,processing_CAD_per_t=PROCESS,density_t_m3=DENSITY,slope="five upward neighbors; nominal 45 deg along grid axes, not an engineered slope",method="maximum closure via min-cut; bench-down precedence order",disclaimer="synthetic educational optimization; no operational mine plan")
    (out/"pit_summary.json").write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2),flush=True)
if __name__=="__main__":
    import sys
    export(sys.argv[1] if len(sys.argv)>1 else "output/data")

