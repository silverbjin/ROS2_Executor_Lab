"""제공 테스트 (판정 공개·수정 금지) — 총 48케이스.

앵커 4 + 축 보존 6 + 직교 12 + det 12 + 역회전 12 + 합성 순서
반례 1 + euler_zyx 1 = 48. 각도 parametrize는 [0.0, 0.3, 1.0, pi/2]
통일. 기대값 공개는 판정 기준 공개이며 솔루션 구현을 포함하지 않는다.
성질 테스트(직교·det·역회전)만으로는 부호 반전·전치 구현을 잡지
못하므로 앵커 4쌍이 규약 판정의 핵심이다(P03 §3.2).
Starter 상태에서는 48케이스 전부 NotImplementedError로 실패하는
것이 정상이다(TODO-1~2 완성 후 전부 PASS가 판정 기준).
관련 슬라이드: S-30(앵커 예상값 기록), S-31(축별 회전 구현),
S-36(pytest 성질 테스트의 맹점), S-37(pytest 실행).
"""
import numpy as np
import pytest

from rotation import euler_zyx, rot_x, rot_y, rot_z

ANGLES = [0.0, 0.3, 1.0, np.pi / 2]
FUNCS = [rot_x, rot_y, rot_z]
E = np.eye(3)


# ----------------------------------------------------------------------
# 앵커 4쌍 — 규약 판정의 핵심 (성질 테스트의 맹점을 잡는다)
# ----------------------------------------------------------------------

@pytest.mark.parametrize("func,vec,expected", [
    (rot_x, E[1], E[2]),    # Rx(90도) e_y = e_z
    (rot_y, E[2], E[0]),    # Ry(90도) e_z = e_x
    (rot_y, E[0], -E[2]),   # Ry(90도) e_x = -e_z
    (rot_z, E[0], E[1]),    # Rz(90도) e_x = e_y
])
def test_anchor_basis_vectors(func, vec, expected):
    assert np.allclose(func(np.pi / 2) @ vec, expected, atol=1e-9)


# ----------------------------------------------------------------------
# 축 보존 6케이스
# ----------------------------------------------------------------------

@pytest.mark.parametrize("axis,func", [(0, rot_x), (1, rot_y), (2, rot_z)])
@pytest.mark.parametrize("theta", [0.3, np.pi / 2])
def test_axis_preserved(axis, func, theta):
    assert np.allclose(func(theta) @ E[axis], E[axis], atol=1e-9)


# ----------------------------------------------------------------------
# 성질 테스트 36케이스 — 직교 12 + det 12 + 역회전 12
# (앵커 없이 이 성질만으로는 규약 정확성을 주장할 수 없다)
# ----------------------------------------------------------------------

@pytest.mark.parametrize("func", FUNCS)
@pytest.mark.parametrize("theta", ANGLES)
def test_orthogonal(func, theta):
    R = func(theta)
    assert np.allclose(R @ R.T, E, atol=1e-9)


@pytest.mark.parametrize("func", FUNCS)
@pytest.mark.parametrize("theta", ANGLES)
def test_det_one(func, theta):
    assert np.isclose(np.linalg.det(func(theta)), 1.0, atol=1e-9)


@pytest.mark.parametrize("func", FUNCS)
@pytest.mark.parametrize("theta", ANGLES)
def test_inverse_is_transpose(func, theta):
    R = func(theta)
    assert np.allclose(R.T @ R, E, atol=1e-9)
    assert np.allclose(R @ R.T, E, atol=1e-9)


# ----------------------------------------------------------------------
# 합성 순서 반례 1 + euler_zyx 1
# ----------------------------------------------------------------------

def test_composition_order_matters():
    a = rot_y(0.5) @ rot_z(0.5)
    b = rot_z(0.5) @ rot_y(0.5)
    assert not np.allclose(a, b)
    assert abs(np.linalg.norm(a - b) - 0.346) <= 0.001


def test_euler_zyx_matches_composition():
    yaw, pitch, roll = np.radians([10.0, 20.0, 30.0])
    assert np.allclose(euler_zyx(yaw, pitch, roll),
                       rot_z(yaw) @ rot_y(pitch) @ rot_x(roll), atol=1e-9)
