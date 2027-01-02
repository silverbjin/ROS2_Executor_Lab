"""속도 변환과 DLS (TODO 1~2·5, 슬라이드 S37·S39·S50)."""
from __future__ import annotations
import math

L1, L2 = 0.30, 0.25


def jacobian(theta1: float, theta2: float) -> list[list[float]]:
    s1, c1 = math.sin(theta1), math.cos(theta1)
    s12, c12 = math.sin(theta1 + theta2), math.cos(theta1 + theta2)
    return [[-L1 * s1 - L2 * s12, -L2 * s12],
            [L1 * c1 + L2 * c12, L2 * c12]]


def forward_velocity(theta1: float, theta2: float,
                     joint_velocity: tuple[float, float]) -> tuple[float, float]:
    """TODO 1 (S37): 관절 속도를 손끝 속도로 변환하라."""
    raise NotImplementedError("TODO 1: forward_velocity")


def inverse_velocity(theta1: float, theta2: float,
                     cartesian_velocity: tuple[float, float]) -> tuple[float, float]:
    """TODO 2 (S39): 손끝 속도를 관절 속도로 변환하라 (pinv 개념)."""
    raise NotImplementedError("TODO 2: inverse_velocity")


def dls_velocity(theta1: float, theta2: float,
                 cartesian_velocity: tuple[float, float],
                 damping: float = 0.05) -> tuple[float, float]:
    """TODO 5 (S50): damped least squares로 관절 속도를 계산하라."""
    raise NotImplementedError("TODO 5: dls_velocity")
