"""Deterministic cell declustering example; no rendering dependency."""
import numpy as np

P = np.array([(x,y) for y in [7.1,7.7,8.3,8.9] for x in [2.1,2.6,3.1,3.6,4.1]]+
    [(.9,1.1),(3.2,1.4),(5.8,1.2),(8.2,1.4),(10.7,1.),(1.2,3.7),
     (4.2,3.5),(6.5,3.9),(9.3,3.4),(11.1,5.2),(1.1,5.6),(6.7,6.3),
     (9.1,6.8),(10.9,9.5),(6.5,10.6),(1.,10.9)])
Z = np.array([5.8,6.3,6.9,7.2,6.6,6.2,7.,7.8,7.4,6.7,6.,7.1,8.1,7.7,7.,
              5.5,6.5,7.3,7.,6.1,1.1,1.5,2.1,1.8,1.2,1.6,2.8,2.4,1.9,
              1.4,2.2,3.1,2.5,1.8,2.9,2.6])
N = len(Z)
CLUSTER = np.arange(N)<20
RAW = np.ones(N)/N
SIZE = 3.
BINS = np.arange(0,11,2)
SIZES = np.array([.25,.5,1,1.5,2,2.5,3,3.5,4,5,6,8,12,20,40])

def single(points, size, origin):
    """Half-open cells with floor convention, equal total weight per occupied cell."""
    cells = np.floor((np.asarray(points)-np.asarray(origin))/np.asarray(size)).astype(int)
    keys, inv, counts = np.unique(cells,axis=0,return_inverse=True,return_counts=True)
    return 1./(len(keys)*counts[inv]), keys, inv, counts

def offsets(size):
    # Deterministic teaching quadrature, not a claim of convergence.
    return [(size*i/5,size*j/5) for i in range(5) for j in range(5)]

def ensemble(size):
    return np.array([single(P,size,o)[0] for o in offsets(size)])

def weights(size):
    return ensemble(size).mean(axis=0)

W = weights(SIZE)
W0 = single(P,SIZE,(0,0))[0]
MEANS = np.array([weights(s) @ Z for s in SIZES])
RAW_MEAN = float(RAW @ Z)
MEAN = float(W @ Z)
RAW_HIST = np.histogram(Z,BINS,weights=RAW)[0]
WEIGHT_HIST = np.histogram(Z,BINS,weights=W)[0]

# Small 3D extension, deliberately a separate dataset.
P3 = np.array([[.5,.5,.5],[.8,.5,.7],[.6,1.,1.2],[1.1,.9,.8],
               [2.8,.7,.5],[.7,2.8,.7],[2.8,2.7,2.6]])
W3, KEYS3, INV3, COUNTS3 = single(P3,2.,(0,0,0))

def validate():
    for s in SIZES:
        for o in offsets(s):
            w,keys,inv,counts=single(P,s,o)
            assert np.isclose(w.sum(),1)
            assert np.allclose(np.bincount(inv,weights=w),1/len(keys))
        assert np.isclose(weights(s).sum(),1)
    assert np.isclose(RAW_MEAN,4.697222222222223)
    assert np.isclose(MEAN,2.7915917086834736)
    assert np.isclose(W[CLUSTER].sum(),.1602139822595705)
    assert np.isclose(W0 @ Z,2.7333333333333334)
    assert np.allclose(weights(.25),RAW)
    assert np.allclose(single(P,40,(0,0))[0],RAW)
    assert np.isclose(RAW_HIST.sum(),1) and np.isclose(WEIGHT_HIST.sum(),1)
    assert np.allclose(np.bincount(INV3,weights=W3),.25)

if __name__ == "__main__":
    validate()
    print(f"Raw {RAW_MEAN:.6f}; declustered {MEAN:.6f}; cluster share {W[CLUSTER].sum():.6f}")
    print(list(zip(SIZES.tolist(),MEANS.tolist())))
