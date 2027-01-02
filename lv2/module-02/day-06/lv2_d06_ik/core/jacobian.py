"""Jacobian 교차 검증 (TODO 3~4, 슬라이드 S48·S49)."""
from __future__ import annotations
from core.ik import fk


def analytic_jacobian(theta1: float, theta2: float) -> list[list[float]]:
    """TODO 3 (S48): 해석적 Jacobian 2x2를 반환하라."""
    raise NotImplementedError("TODO 3: analytic_jacobian")


def numeric_jacobian(theta1: float, theta2: float, eps: float = 1e-6) -> list[list[float]]:
    """TODO 4 (S49): 중앙 차분 수치 Jacobian을 반환하라."""
    raise NotImplementedError("TODO 4: numeric_jacobian")
