"""해석적 IK와 NR 반복 (TODO 1~2·5, 슬라이드 S37·S39·S50)."""
from __future__ import annotations
import math

L1, L2 = 0.30, 0.25


def fk(theta1: float, theta2: float) -> tuple[float, float]:
    return (L1 * math.cos(theta1) + L2 * math.cos(theta1 + theta2),
            L1 * math.sin(theta1) + L2 * math.sin(theta1 + theta2))


def cosine_d(x: float, y: float) -> float:
    """TODO 2 (S39): 코사인 법칙 D 값을 계산하라."""
    raise NotImplementedError("TODO 2: cosine_d")


def analytic_ik(x: float, y: float) -> list[tuple[float, float]]:
    """TODO 1 (S37): elbow-up/down 두 해를 반환하라. 도달 불가면 빈 리스트.

    힌트: theta2 = atan2(±sqrt(1-D²), D), theta1은 atan2로 구한다.
    """
    raise NotImplementedError("TODO 1: analytic_ik")


def newton_raphson_ik(x: float, y: float, guess: tuple[float, float],
                      iterations: int = 50, tolerance: float = 1e-9) -> tuple[float, float, float]:
    """TODO 5 (S50): NR 반복으로 (theta1, theta2, 최종 오차)를 반환하라."""
    raise NotImplementedError("TODO 5: newton_raphson_ik")
