"""Verified packing constructions. Units are sphere diameters, cube side=10."""
import numpy as np
from math import sqrt
H=sqrt(3)/2
def square(k,offset=False):
    if not offset:return [(i+.5,j+.5,k+.5) for i in range(10) for j in range(10)]
    odd=k%2
    return [(i+.5+.5*odd,j+.5+.5*odd,.5+k/sqrt(2)) for i in range(10-odd) for j in range(10-odd)]
def hexagonal(k):
    odd=k%2
    return [(i+.5+.5*((j+odd)%2),.5+j*H+odd*H/3,.5+k*sqrt(2/3))
            for j in range(11) for i in range(10-((j+odd)%2))]
LAYERS=[[square(k) for k in range(10)],[square(k,True) for k in range(13)],[hexagonal(k) for k in range(12)]]
TOTALS=[sum(map(len,L)) for L in LAYERS]
assert TOTALS==[1000,1186,1254]
assert [len(L) for L in LAYERS[1]]==[100,81]*6+[100]
assert [len(L) for L in LAYERS[2]]==[105,104]*6
for L in LAYERS:
    p=np.array([v for layer in L for v in layer])
    assert np.all(p>=.5-1e-9) and np.all(p<=9.5+1e-9)
    for i in range(len(p)-1):
        assert np.min(np.sum((p[i+1:]-p[i])**2,axis=1))>=1-1e-9
