"""학생용 변환 블록 점검 테스트.

판정용 앵커 수치는 포함하지 않는다. 구조·직교성·기본 방향을 확인한다.
"""

import math

import numpy as np
import pytest

from src.transforms import dh_transform, rot_z, trans_x


def assert_rotation_is_valid(transform: np.ndarray) -> None:
    rotation = transform[:3, :3]
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1e-9)
    assert np.linalg.det(rotation) == pytest.approx(1.0, abs=1e-9)
    np.testing.assert_allclose(transform[3], [0.0, 0.0, 0.0, 1.0], atol=1e-9)


def test_rot_z_identity_and_quarter_turn_direction() -> None:
    np.testing.assert_allclose(rot_z(0.0), np.eye(4), atol=1e-9)

    rotated_x_axis = rot_z(math.pi / 2.0)[:3, 0]
    np.testing.assert_allclose(rotated_x_axis, [0.0, 1.0, 0.0], atol=1e-9)
    assert_rotation_is_valid(rot_z(0.37))


def test_trans_x_moves_point_along_x() -> None:
    point = np.array([0.1, -0.2, 0.3, 1.0])
    moved = trans_x(0.4) @ point
    np.testing.assert_allclose(moved, [0.5, -0.2, 0.3, 1.0], atol=1e-9)


def test_dh_transform_structure_and_pure_link_translation() -> None:
    transform = dh_transform(theta=0.0, d=0.0, a=0.2, alpha=0.0)
    np.testing.assert_allclose(transform[:3, 3], [0.2, 0.0, 0.0], atol=1e-9)
    assert_rotation_is_valid(dh_transform(theta=0.4, d=0.1, a=0.2, alpha=-0.3))
