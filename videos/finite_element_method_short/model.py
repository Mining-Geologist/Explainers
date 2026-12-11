"""Actual 2D plane-stress constant-strain triangular FEM, SI units.
Linear elastic aluminum-like beam, uniformly distributed end traction.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
L,H=4.,.8
NX,NY=24,6
E,NU,THICK,F=70e9,.33,.10,15000.
P=np.array([(x,y) for x in np.linspace(0,L,NX+1) for y in np.linspace(-H/2,H/2,NY+1)])
T=[]
for i in range(NX):
    for j in range(NY):
        a=i*(NY+1)+j;b=a+NY+1;c=b+1;d=a+1
        T.extend([(a,b,c),(a,c,d)])
T=np.array(T)
D=E/(1-NU**2)*np.array([[1,NU,0],[NU,1,0],[0,0,(1-NU)/2]])
B=[];KES=[];DOFS=[]
for tri in T:
    q=P[tri];x,y=q.T;twice=np.linalg.det(np.c_[np.ones(3),q]);assert twice>0
    b=np.roll(y,-1)-np.roll(y,-2);c=np.roll(x,-2)-np.roll(x,-1)
    mat=np.zeros((3,6));mat[0,::2]=b;mat[1,1::2]=c;mat[2,::2]=c;mat[2,1::2]=b;mat/=twice
    B.append(mat);KES.append(THICK*twice/2*(mat.T@D@mat));DOFS.append(np.ravel(np.c_[2*tri,2*tri+1]))
B,KES,DOFS=map(np.array,(B,KES,DOFS));ND=2*len(P)
ROW=np.repeat(DOFS,6,axis=1);COL=np.tile(DOFS,(1,6))
K=coo_matrix((KES.ravel(),(ROW.ravel(),COL.ravel())),shape=(ND,ND)).tocsr()
LOAD=np.zeros(ND);TIP=np.flatnonzero(P[:,0]==L)
weights=np.ones(len(TIP));weights[[0,-1]]=.5;LOAD[2*TIP+1]=-F*weights/weights.sum()
FIXED=np.flatnonzero(np.repeat(P[:,0]==0,2));FREE=np.setdiff1d(np.arange(ND),FIXED)
U=np.zeros(ND);U[FREE]=spsolve(K[FREE][:,FREE],LOAD[FREE]);REACTION=K@U-LOAD
STRAIN=np.einsum('tij,tj->ti',B,U[DOFS]);STRESS=STRAIN@D.T
VM=np.sqrt(STRESS[:,0]**2-STRESS[:,0]*STRESS[:,1]+STRESS[:,1]**2+3*STRESS[:,2]**2)
assert np.linalg.norm(REACTION[FREE])<1e-5
assert abs(REACTION[FIXED[1::2]].sum()-F)<1e-5
assert abs(U@K@U-U@LOAD)<1e-6
assert np.allclose(K.toarray(),K.toarray().T,rtol=1e-10,atol=1e-5)
assert len(P)==175 and len(T)==288 and len(FREE)==336
TIP_MM=-U[2*TIP+1].mean()*1000
assert abs(TIP_MM-.98550689)<1e-6
MAX_MPA=VM.max()/1e6
UE=U.reshape(-1,2)
EXAG=500.
DEMO=20
