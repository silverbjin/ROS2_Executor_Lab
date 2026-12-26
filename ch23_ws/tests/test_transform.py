"""CH23 제공 테스트 (판정 공개·수정 금지) — 총 19케이스.

점 앵커 1·방향 앵커 1·합성 순서 1·왕복 3·역변환 성질 3·
inv 일치 3·반사 허용 1·입력 계약 6 = 19 (P03 §3.2).
Starter 상태에서는 입력 계약 6케이스 PASS, 나머지 13케이스가
전부 NotImplementedError로 실패하는 것이 정상이다.
실행: 워크스페이스 루트에서 python3 -m pytest tests/ -v
(import 경로는 루트 conftest.py가 src/를 추가해 고정한다.)
"""
import math

import numpy as np
import pytest

from rotation import rot_x, rot_z
from transform import inv_T, make_T

H = math.pi / 2
T_A = None  # make_T는 TODO라 모듈 로드 시점에 만들 수 없다


def t_a():
    return make_T(rot_z(H), (1, 0, 0))


def t_t():
    return make_T(np.eye(3), (0, 2, 0))


TRANSFORMS = [
    ("T_a", lambda: make_T(rot_z(H), (1, 0, 0))),
    ("T_b", lambda: make_T(rot_z(math.radians(40)), (1, 0.6, 0.3))),
    ("T_c", lambda: make_T(rot_x(math.radians(30)) @ rot_z(math.radians(40)),
                           (0.5, -1, 2))),
]


def test_point_anchor():
    assert np.allclose(t_a() @ [1, 0, 0, 1], [1, 1, 0, 1], atol=1e-9)


def test_direction_anchor():
    # 방향 w=0: 병진 미적용
    assert np.allclose(t_a() @ [1, 0, 0, 0], [0, 1, 0, 0], atol=1e-9)


def test_composition_order_matters():
    left = t_a() @ t_t(); right = t_t() @ t_a()
    assert np.allclose(left[:3, 3], [-1, 0, 0], atol=1e-9)
    assert np.allclose(right[:3, 3], [1, 2, 0], atol=1e-9)
    assert abs(np.linalg.norm(left - right) - 2.828) <= 0.001
    assert not np.allclose(left, right)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_roundtrip_point(name, make):
    T = make(); p = np.array([1., 2, 3, 1])
    assert np.allclose(inv_T(T) @ (T @ p), p, atol=1e-9)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_inverse_property(name, make):
    T = make()
    assert np.allclose(inv_T(T) @ T, np.eye(4), atol=1e-9)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_inverse_matches_numpy(name, make):
    T = make()
    assert np.allclose(inv_T(T), np.linalg.inv(T), atol=1e-9)


def test_reflection_accepted():
    # 전제는 회전이 아닌 직교: 반사(det=-1)에서도 공식 성립
    T = make_T(np.diag([1., 1, -1]), (1, 0, 0))
    assert np.allclose(inv_T(T) @ T, np.eye(4), atol=1e-9)


BAD_INPUTS = [
    ("scale_R", lambda: make_T(2 * np.eye(3), (0, 0, 0))),
    ("shear_R", lambda: make_T([[1., 0.5, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("R_shape", lambda: make_T(np.eye(2, 3), (0, 0, 0))),
    ("nan_R", lambda: make_T([[np.nan, 0, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("last_row", lambda: inv_T(np.array(
        [[1., 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 2]]))),
    ("scale_block", lambda: inv_T(np.diag([2., 2, 2, 1]))),
]


@pytest.mark.parametrize("name,call", BAD_INPUTS, ids=[n for n, _ in BAD_INPUTS])
def test_input_contract(name, call):
    with pytest.raises(ValueError):
        call()
