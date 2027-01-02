import numpy as np
from interpolation import (
    slerp_manual,
    nlerp,
    quintic_coeffs,
    quintic_eval,
    linear_path,
    cubic_spline_path,
)
from rotation import quat_from_axis_angle

Q0 = np.array([1.0, 0, 0, 0])
Q1 = quat_from_axis_angle([0, 0, 1], np.pi / 2)


def test_slerp_endpoints_unit_midpoint():
    qs = slerp_manual(Q0, Q1, [0, 0.5, 1.0])
    assert np.allclose(np.linalg.norm(qs, axis=1), 1, atol=1e-12)
    assert np.allclose(qs[0], Q0, atol=1e-12) and np.allclose(qs[-1], Q1, atol=1e-12)
    assert np.allclose(qs[1], quat_from_axis_angle([0, 0, 1], np.pi / 4), atol=1e-12)


def test_slerp_shortest_path_sign_flip():
    assert np.allclose(
        slerp_manual(Q0, -Q1, 0.5), slerp_manual(Q0, Q1, 0.5), atol=1e-12
    )


def test_nlerp_unit_but_angle_differs():
    q = nlerp(Q0, Q1, 0.25)
    assert np.isclose(np.linalg.norm(q), 1)
    assert not np.allclose(q, slerp_manual(Q0, Q1, 0.25), atol=1e-6)


def test_quintic_boundary():
    c = quintic_coeffs(0.0, 2.0, 3.0)
    p0, v0, a0 = quintic_eval(c, 0.0)
    p1, v1, a1 = quintic_eval(c, 3.0)
    assert np.allclose([p0, v0, a0, p1, v1, a1], [0, 0, 0, 2, 0, 0], atol=1e-10)


def test_paths_pass_waypoints():
    W = np.array([[0.0, 0, 0], [1, 1, 0], [2, 0, 1], [3, 1, 1]])
    t = np.linspace(0, 1, 4)
    assert np.allclose(linear_path(W, t), W, atol=1e-12)
    assert np.allclose(cubic_spline_path(W, t), W, atol=1e-10)
