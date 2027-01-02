"""학생용 FK·시각화 좌표 점검 테스트.

판정용 앵커 수치는 포함하지 않는다. 길이 보존과 도달 반경을 확인한다.
"""

import math

import numpy as np
import pytest

from src.fk import forward_kinematics
from src.visualize import joint_positions, sample_workspace


def test_forward_kinematics_structure_and_straight_arm() -> None:
    transform = forward_kinematics([0.2, 0.1], [0.0, 0.0])
    np.testing.assert_allclose(transform[:3, 3], [0.3, 0.0, 0.0], atol=1e-9)

    rotation = transform[:3, :3]
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1e-9)
    assert np.linalg.det(rotation) == pytest.approx(1.0, abs=1e-9)


def test_forward_kinematics_rejects_mismatched_inputs() -> None:
    with pytest.raises(ValueError):
        forward_kinematics([0.2, 0.1], [0.0])


def test_joint_positions_preserve_segment_lengths() -> None:
    link_lengths = [0.2, 0.1, 0.05]
    positions = joint_positions(link_lengths, [0.3, -0.5, 0.8])

    assert positions.shape == (4, 2)
    np.testing.assert_allclose(positions[0], [0.0, 0.0], atol=1e-9)

    segment_lengths = np.linalg.norm(np.diff(positions, axis=0), axis=1)
    np.testing.assert_allclose(segment_lengths, link_lengths, atol=1e-9)


def test_sample_workspace_stays_within_reach() -> None:
    link_lengths = [0.2, 0.1]
    points = sample_workspace(
        link_lengths,
        [(-math.pi, math.pi), (-math.pi, math.pi)],
        samples_per_joint=15,
    )

    assert points.shape == (225, 2)
    radii = np.linalg.norm(points, axis=1)
    assert np.max(radii) <= sum(link_lengths) + 1e-9
