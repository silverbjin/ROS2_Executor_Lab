"""제공 테스트 24케이스 (판정 공개·수정 금지, P03 §3.2).

앵커 1·순서 반례 1·왕복 2·벡터화 1·빈 점군 1·방향 1·입력 계약 6·
축-각 재구성 3·축 부호 쌍 1·theta 경계 2·회전 검증 3·쿼터니언 2.
Starter 상태: 입력 계약 6 + 회전 검증 3 PASS, 나머지 15케이스
NotImplementedError 실패가 정상이다.
기준: T_base_link=make_T(rot_z(30도),(0,0,0.4)),
T_link_cam=make_T(rot_y(20도),(0.1,0,0.2)), p_cam=(2.0,0.4,0.5)
(x 전방 예시 규약).
"""
import math

import numpy as np
import pytest

from coordinate_chain import (axis_angle_from_rotation, camera_direction_to_base,
                              camera_point_to_base, camera_points_to_base,
                              compose_chain, quaternion_from_axis_angle)
from rotation import rot_x, rot_y, rot_z
from transform import inv_T, make_T

T_BL = make_T(rot_z(math.radians(30)), (0, 0, 0.4))
T_LC = make_T(rot_y(math.radians(20)), (0.1, 0, 0.2))
P_CAM = np.array([2., 0.4, 0.5])
P_BASE = np.array([1.66229697, 1.42160782, 0.38580602])


def rodrigues(axis, theta):
    n = np.array(axis, float); n = n / np.linalg.norm(n)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0.]])
    return np.eye(3) + math.sin(theta) * K + (1 - math.cos(theta)) * (K @ K)


def test_chain_anchor():
    T = compose_chain(T_BL, T_LC)
    assert np.allclose(camera_point_to_base(P_CAM, T), P_BASE, atol=1e-9)


def test_order_counterexample():
    wrong = camera_point_to_base(P_CAM, compose_chain(T_LC, T_BL))
    assert np.allclose(wrong, [1.84747497, 1.34641016, 0.52173112], atol=1e-9)
    assert abs(np.linalg.norm(wrong - P_BASE) - 0.242) <= 0.001
    assert not np.allclose(wrong, P_BASE)


@pytest.mark.parametrize("T", [T_BL @ T_LC, T_LC @ T_BL])
def test_roundtrip_restores(T):
    p = camera_point_to_base(P_CAM, T)
    assert np.allclose(camera_point_to_base(p, inv_T(T)), P_CAM, atol=1e-9)


def test_points_vectorized():
    T = compose_chain(T_BL, T_LC)
    pts = np.array([P_CAM, [0., 0, 0], [1., 1, 1]])
    out = camera_points_to_base(pts, T)
    loop = np.array([camera_point_to_base(x, T) for x in pts])
    assert out.shape == (3, 3) and np.allclose(out, loop, atol=1e-9)
    assert np.allclose(out[1], [0.08660254, 0.05, 0.6], atol=1e-9)


def test_empty_points():
    out = camera_points_to_base(np.empty((0, 3)), compose_chain(T_BL, T_LC))
    assert out.shape == (0, 3)


def test_direction_no_translation():
    d = camera_direction_to_base([1, 0, 0], compose_chain(T_BL, T_LC))
    assert np.allclose(d, [0.81379768, 0.46984631, -0.34202014], atol=1e-9)
    assert abs(np.linalg.norm(d) - 1) <= 1e-9


@pytest.mark.parametrize("fn", [
    lambda: camera_point_to_base([1., 2], T_BL @ T_LC),
    lambda: camera_point_to_base([1., np.nan, 0], T_BL @ T_LC),
    lambda: camera_points_to_base(np.zeros((2, 2)), T_BL @ T_LC),
    lambda: camera_points_to_base([[1., np.nan, 0]], T_BL @ T_LC),
    lambda: compose_chain(np.array([[1., 0, 0, 0], [0, 1, 0, 0],
                                    [0, 0, 1, 0], [0, 0, 1, 1]]), T_LC),
    lambda: compose_chain(make_T(np.eye(3), (0, 0, 0)) * np.diag([2., 2, 2, 1]), T_LC),
])
def test_input_contract(fn):
    with pytest.raises(ValueError):
        fn()


@pytest.mark.parametrize("R", [(T_BL @ T_LC)[:3, :3], rot_z(math.pi / 2),
                               rot_x(math.radians(30)) @ rot_z(math.radians(40))])
def test_axis_angle_reconstruction(R):
    axis, theta = axis_angle_from_rotation(R)
    assert 0 <= theta <= math.pi
    assert np.allclose(rodrigues(axis, theta), R, atol=1e-9)


def test_axis_sign_pair():
    R = (T_BL @ T_LC)[:3, :3]
    axis, theta = axis_angle_from_rotation(R)
    assert np.linalg.norm(rodrigues(-axis, theta) - R) >= 1.0
    assert np.allclose(rodrigues(-axis, -theta), R, atol=1e-9)


@pytest.mark.parametrize("R,theta_deg", [(np.eye(3), 0.0), (rot_z(math.pi), 180.0)])
def test_theta_boundaries(R, theta_deg):
    axis, theta = axis_angle_from_rotation(R)
    assert abs(math.degrees(theta) - theta_deg) <= 1e-6
    if theta_deg == 0.0:
        assert np.allclose(axis, [0, 0, 0])
    else:
        assert abs(abs(axis[2]) - 1) <= 1e-9


@pytest.mark.parametrize("R", [np.diag([1., 1, -1]), 2 * np.eye(3),
                               np.array([[1., 0.5, 0], [0, 1, 0], [0, 0, 1]])])
def test_rotation_validation(R):
    with pytest.raises(ValueError):
        axis_angle_from_rotation(R)


def test_quaternion_from_axis_angle():
    axis, theta = axis_angle_from_rotation((T_BL @ T_LC)[:3, :3])
    q = quaternion_from_axis_angle(axis, theta)
    expected = np.array([0.951251, -0.044943, 0.167731, 0.254887])
    assert abs(abs(float(np.dot(q, expected))) - 1) <= 1e-6


def test_quaternion_theta_zero():
    assert np.allclose(quaternion_from_axis_angle([0, 0, 0], 0.0), [1, 0, 0, 0])
