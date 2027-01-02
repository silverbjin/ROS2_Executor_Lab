import numpy as np
from estimation import (
    pca_axes,
    kabsch,
    rotation_error_deg,
    fit_plane_lstsq,
    remove_outliers,
)
from rotation import euler_zyx


def cloud(n=60, seed=7):
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n, 3)) * np.array([2.0, 0.6, 0.2])


def test_pca_axes_orthonormal_sorted():
    c, axes, vals = pca_axes(cloud())
    assert np.allclose(axes @ axes.T, np.eye(3), atol=1e-10)
    assert vals[0] >= vals[1] >= vals[2]


def test_kabsch_recovers_rotation_det1():
    P = cloud()
    R_true = euler_zyx(0.5, -0.3, 0.2)
    t_true = np.array([0.4, -0.2, 1.0])
    Q = P @ R_true.T + t_true
    R, t = kabsch(P, Q)
    assert np.isclose(np.linalg.det(R), 1.0, atol=1e-10)
    assert rotation_error_deg(R, R_true) < 1e-8
    assert np.allclose(t, t_true, atol=1e-10)


def test_plane_and_outliers():
    rng = np.random.default_rng(3)
    xy = rng.uniform(-1, 1, (80, 2))
    z = 0.5 * xy[:, 0] - 0.3 * xy[:, 1] + 1.0
    P = np.column_stack([xy, z])
    P[0, 2] += 2.0
    coef, res = fit_plane_lstsq(P)
    kept = remove_outliers(P, 0.2)
    assert len(kept) < len(P)
    coef2, _ = fit_plane_lstsq(kept)
    assert np.allclose(coef2, [0.5, -0.3, 1.0], atol=0.05)
