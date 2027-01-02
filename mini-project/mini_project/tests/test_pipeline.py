import numpy as np, pytest
from rotation import euler_zyx, rot_z
from transform import make_T
from pose_pipeline import PosePipeline


def pipe():
    return PosePipeline(make_T(euler_zyx(0.4, -0.2, 0.1), [0.5, -0.3, 1.2]))


def test_round_trip():
    p = pipe()
    pts = np.array([[0.0, 0, 1], [0.2, -0.1, 0.8], [-0.3, 0.4, 1.5]])
    assert np.allclose(p.base_to_cam(p.cam_to_base(pts)), pts, atol=1e-12)


def test_single_point_and_anchor():
    p = PosePipeline(make_T(rot_z(np.pi / 2), [1.0, 0, 0]))
    assert np.allclose(p.cam_to_base([1.0, 0, 0]), [1.0, 1, 0], atol=1e-12)


def test_object_pose_composition_order():
    p = pipe()
    T_cam_obj = make_T(rot_z(0.3), [0.0, 0, 0.7])
    T = p.object_pose_base(T_cam_obj)
    pts = np.array([[0.1, 0.0, 0.0]])
    from transform import apply_T

    assert np.allclose(
        apply_T(T, pts), p.cam_to_base(apply_T(T_cam_obj, pts)), atol=1e-12
    )
