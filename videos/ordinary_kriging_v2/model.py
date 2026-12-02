"""Reproducible 3D point-kriging example. No Manim dependency."""
import numpy as np

COLLARS = np.array([[0., 0.], [1.2, .5], [7., 4.], [3., 7.]])
DEPTHS = np.array([1., 3., 5.])
P = np.array([[x, y, -d] for x, y in COLLARS for d in DEPTHS])
Z = np.array([1.2, 2., 3.4, 1.5, 2.4, 3.1, 5.1, 7.2, 6.3, 2.7, 4.5, 5.4])
TARGET = np.array([4., 2.5, -3.])
SCALES = np.array([4., 3., 2.])

def covariance(a, b):
    a, b = np.atleast_2d(a), np.atleast_2d(b)
    return np.exp(-np.linalg.norm((a[:, None, :] - b[None, :, :]) / SCALES, axis=2))

C = covariance(P, P)
N = len(P)
K = np.block([[C, np.ones((N, 1))], [np.ones((1, N)), np.zeros((1, 1))]])

def predict(points):
    c = covariance(P, points)
    sol = np.linalg.solve(K, np.vstack([c, np.ones((1, c.shape[1]))]))
    w, mu = sol[:-1], sol[-1]
    return w, Z @ w, np.maximum(0., 1 - np.sum(w*c, axis=0) - mu)

W, EST, VAR = predict(TARGET)
W, EST, VAR = W[:, 0], float(EST[0]), float(VAR[0])
d = np.linalg.norm(P - TARGET, axis=1)
IDW = d**-2
IDW /= IDW.sum()
IDW_EST = float(IDW @ Z)
HOLE_W = W.reshape(4, 3).sum(axis=1)
HOLE_IDW = IDW.reshape(4, 3).sum(axis=1)

def validate():
    assert np.isclose(W.sum(), 1.)
    assert np.isclose(EST, 4.488706542236595)
    assert np.isclose(VAR, 0.6917527154433444)
    assert np.isclose(IDW_EST, 3.9494101682802163)
    w, p, v = predict(P)
    assert np.allclose(w, np.eye(N))
    assert np.allclose(p, Z)
    assert np.allclose(v, 0.)
    assert HOLE_W[0] < 0

if __name__ == "__main__":
    validate()
    print(f"OK: {EST:.6f} g/t; variance {VAR:.6f}; IDW {IDW_EST:.6f}")
