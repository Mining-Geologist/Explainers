"""Reproducible normal-score example using the standard library only."""
from statistics import NormalDist
import numpy as np

N=81
# Deterministic skewed synthetic grades, strictly increasing (no ties).
RANK=np.arange(1,N+1)
P=(RANK-.5)/N
Z=.15+np.exp(4.1*P-1.6)
NORMAL=NormalDist()
Y=np.array([NORMAL.inv_cdf(float(p)) for p in P])
MID=N//2
EXAMPLE=64
RAW_EDGES=np.linspace(0,13,14)
NORMAL_EDGES=np.linspace(-3,3,13)

def validate():
    assert np.all(np.diff(Z)>0)
    assert np.all(np.diff(Y)>0)
    assert np.allclose([NORMAL.cdf(float(y)) for y in Y],P)
    assert abs(Y.mean())<1e-12
    assert .95<Y.std()<1.
    assert Y[MID]==0
    assert np.isclose(np.interp(Y[EXAMPLE],Y,Z),Z[EXAMPLE])
    assert np.histogram(Z,RAW_EDGES)[0].sum()==N
    assert np.histogram(Y,NORMAL_EDGES)[0].sum()==N

if __name__=="__main__":
    validate()
    print(f"Example: rank {EXAMPLE+1}/{N}, p={P[EXAMPLE]:.5f}, grade={Z[EXAMPLE]:.4f}, score={Y[EXAMPLE]:.4f}")
