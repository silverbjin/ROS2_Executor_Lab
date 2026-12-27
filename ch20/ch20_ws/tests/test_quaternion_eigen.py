"""CH20 통합 제공 테스트 (판정 공개·수정 금지) — 총 28케이스.

신규 설계(통합설계 §4.5): 쿼터니언 앵커·합성 순서·이중 피복 8,
SLERP 비대칭·부호 뒤집기·폴백 4, 고유값 집합·대각화·ODE·
스펙트럼 5, 축 부호 쌍·θ 경계·회전 검증(CH24 케이스 이동) 6,
입력 계약 5 = 28. Starter 상태에서는 입력 계약 5케이스 PASS,
나머지 23케이스가 전부 NotImplementedError로 실패하는 것이
정상이다. eig 순서·고유벡터 부호는 집합·잔차로 판정하고,
scipy 결과는 assert하지 않는다(해설 한정·평가 제외).
실행: 워크스페이스 루트에서 python3 -m pytest tests/ -v
(import 경로는 루트 conftest.py가 src/를 추가해 고정한다.)
쿼터니언 표기는 전부 (w,x,y,z), ROS2 순서는 (x,y,z,w)다.
"""
import math

import numpy as np
import pytest

from axis_angle import axis_angle_from_rotation, quaternion_from_axis_angle
from eigen_lab import (eigen_residual, is_diagonalizable, ode_stability,
                       spectral_check)
from quaternion import (nlerp, quat_conjugate, quat_from_axis_angle,
                        quat_from_ros2_xyzw, quat_inverse,
                        quat_multiply_wxyz, quat_to_matrix,
                        quat_to_ros2_xyzw, rotate_vector, slerp)
from rotation import rot_y, rot_z

# --- 공용 앵커 값 ((w,x,y,z) 규약) ---

S = math.sqrt(2) / 2
Q0 = np.array([1., 0, 0, 0])
Q_Z90 = np.array([S, 0, 0, S])
Q_X90 = np.array([S, S, 0, 0])
RZ90 = np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]])
A = np.array([[4., 1], [2, 3]])
R_CHAIN = rot_z(math.radians(30)) @ rot_y(math.radians(20))


def angle_deg(q):
    return math.degrees(2 * math.acos(min(1.0, abs(q[0])
                                           / np.linalg.norm(q))))


# --- 인코딩·성분 순서 (TODO-1) ---

@pytest.mark.parametrize("axis,deg,expected", [
    ([0, 0, 2], 90, Q_Z90),          # 비단위 축 정규화
    ([1, 0, 0], 180, [0., 1, 0, 0]),
], ids=["z90_nonunit_axis", "x180"])
def test_encoding_anchor(axis, deg, expected):
    q = quat_from_axis_angle(axis, math.radians(deg))
    assert np.allclose(q, expected, atol=1e-9)
    assert abs(np.linalg.norm(q) - 1) <= 1e-9


def test_ros2_order_roundtrip():
    assert np.allclose(quat_to_ros2_xyzw(Q_Z90), [0, 0, S, S], atol=1e-9)
    assert np.allclose(quat_from_ros2_xyzw([0, 0, S, S]), Q_Z90, atol=1e-9)


# --- 합성 순서·회전·이중 피복·역원 (TODO-2~3) ---

@pytest.mark.parametrize("p,q,expected", [
    (Q_X90, Q_Z90, [0.5, 0.5, -0.5, 0.5]),   # q_x90⊗q_z90: z 먼저
    (Q_Z90, Q_X90, [0.5, 0.5, 0.5, 0.5]),    # 역순은 다른 합성
], ids=["x_after_z", "z_after_x"])
def test_composition_order(p, q, expected):
    assert np.allclose(quat_multiply_wxyz(p, q), expected, atol=1e-9)


def test_rotate_and_matrix_anchor():
    assert np.allclose(rotate_vector(Q_Z90, [1, 0, 0]), [0, 1, 0],
                       atol=1e-9)
    assert np.allclose(quat_to_matrix(Q_Z90), RZ90, atol=1e-9)


def test_double_cover_same_matrix():
    assert np.allclose(quat_to_matrix(-Q_Z90), RZ90, atol=1e-9)
    assert np.allclose(quat_to_matrix(2 * Q_Z90), RZ90, atol=1e-9)


def test_inverse_nonunit():
    q = np.array([1., 0, 0, 1])              # (w,x,y,z) 비단위
    assert np.allclose(quat_inverse(q), [0.5, 0, 0, -0.5], atol=1e-9)
    assert not np.allclose(quat_conjugate(q), quat_inverse(q))
    assert np.allclose(quat_multiply_wxyz(q, quat_inverse(q)), Q0,
                       atol=1e-9)


# --- SLERP·NLERP 비대칭·부호·폴백 (TODO-3) ---

def test_slerp_asymmetric_quarter():
    # t=0.5 대칭점으로는 SLERP·NLERP를 구분할 수 없다
    assert abs(angle_deg(slerp(Q0, Q_Z90, 0.25)) - 22.5) <= 1e-9
    assert abs(angle_deg(slerp(Q0, Q_Z90, 0.5)) - 45.0) <= 1e-9


def test_slerp_sign_flip_shortest():
    assert abs(angle_deg(slerp(Q0, -Q_Z90, 0.5)) - 45.0) <= 1e-9


def test_slerp_fallback_same_pose():
    assert np.allclose(slerp(Q_Z90, Q_Z90, 0.7), Q_Z90, atol=1e-9)


def test_nlerp_asymmetric_gap():
    assert abs(angle_deg(nlerp(Q0, Q_Z90, 0.25)) - 21.60) <= 0.01
    assert abs(angle_deg(nlerp(Q0, Q_Z90, 0.5)) - 45.0) <= 1e-9


# --- 고유값 집합·대각화·ODE·스펙트럼 (TODO-4) ---

def test_eigen_set_and_residual():
    vals = np.linalg.eigvals(A)
    assert sorted(vals.real) == pytest.approx([2.0, 5.0], abs=1e-9)
    assert eigen_residual(A, 5, [1, 1]) <= 1e-9
    assert eigen_residual(A, 2, [1, -2]) <= 1e-9


@pytest.mark.parametrize("dims,n,expected", [
    ([1], 2, False),                 # B=[[2,1],[0,2]] 중복·차원 1
    ([2], 2, True),                  # 단위행렬 중복이나 차원 2
], ids=["defective", "identity"])
def test_diagonalizable_by_dimension(dims, n, expected):
    assert is_diagonalizable(dims, n) is expected


def test_ode_stability_three_cases():
    assert ode_stability([-1, -2]) == "asymptotically_stable"
    assert ode_stability([1j, -1j]) == "marginal"
    assert ode_stability([1, -1]) == "unstable"


def test_spectral_check_sign():
    assert spectral_check([[5., 2], [2, 2]]) == "positive_definite"
    assert spectral_check([[0., 1], [1, 0]]) == "indefinite"


# --- 축-각 복원·부호 쌍·θ 경계 (TODO-5) ---

@pytest.mark.parametrize("R,axis,deg", [
    (RZ90, [0, 0, 1], 90),
    (R_CHAIN, [-0.146, 0.544, 0.826], 35.93),
], ids=["rz90", "chain"])
def test_axis_angle_reconstruction(R, axis, deg):
    got_axis, theta = axis_angle_from_rotation(R)
    assert np.allclose(got_axis, axis, atol=1e-3)
    assert abs(math.degrees(theta) - deg) <= 0.01
    q = quaternion_from_axis_angle(got_axis, theta)
    assert np.allclose(quat_to_matrix(q), R, atol=1e-9)


def test_axis_sign_pair():
    axis, theta = axis_angle_from_rotation(R_CHAIN)
    q = quaternion_from_axis_angle(axis, theta)
    q_axis_only = quaternion_from_axis_angle(-axis, theta)
    q_pair = quaternion_from_axis_angle(-axis, -theta)
    assert not np.allclose(q_axis_only, -q, atol=1e-9)
    assert np.linalg.norm(quat_to_matrix(q_axis_only) - R_CHAIN) > 1.0
    assert np.allclose(quat_to_matrix(q_pair), R_CHAIN, atol=1e-9)


@pytest.mark.parametrize("R,deg,axis_abs", [
    (np.eye(3), 0, [0., 0, 0]),      # θ=0 축 미정의
    (rot_z(math.pi), 180, [0., 0, 1]),  # θ=180 축 부호 임의
], ids=["theta0", "theta180"])
def test_theta_boundaries(R, deg, axis_abs):
    axis, theta = axis_angle_from_rotation(R)
    assert abs(math.degrees(theta) - deg) <= 1e-9
    assert np.allclose(np.abs(axis), axis_abs, atol=1e-9)


def test_quaternion_from_axis_angle_anchor():
    assert np.allclose(quaternion_from_axis_angle([0, 0, 1], math.pi / 2),
                       Q_Z90, atol=1e-9)
    assert np.allclose(quaternion_from_axis_angle([0, 0, 0], 0.0), Q0,
                       atol=1e-9)


# --- 입력 계약: 위반은 ValueError ---

BAD_INPUTS = [
    ("zero_axis", lambda: quat_from_axis_angle([0, 0, 0], 1.0)),
    ("t_out_of_range", lambda: slerp(Q0, Q_Z90, 1.5)),
    ("zero_quat_inverse", lambda: quat_inverse([0., 0, 0, 0])),
    ("zero_eigenvector", lambda: eigen_residual(A, 5, [0, 0])),
    ("asymmetric_spectral", lambda: spectral_check(A)),
    ("reflection_axis", lambda: axis_angle_from_rotation(
        np.diag([1., 1, -1]))),
    ("scale_axis", lambda: axis_angle_from_rotation(2 * np.eye(3))),
]


@pytest.mark.parametrize("name,call", BAD_INPUTS,
                         ids=[n for n, _ in BAD_INPUTS])
def test_input_contract(name, call):
    with pytest.raises(ValueError):
        call()
