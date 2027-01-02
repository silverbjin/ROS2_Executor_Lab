"""특이점 지표와 경보 (TODO 3~4, 슬라이드 S48·S49)."""
from __future__ import annotations
from core.jacobian import jacobian


def sigma_min(theta1: float, theta2: float) -> float:
    """TODO 3 (S48): 최소 특이값을 계산하라."""
    raise NotImplementedError("TODO 3: sigma_min")


def manipulability(theta1: float, theta2: float) -> float:
    """TODO 3 (S48): 조작성 w를 계산하라."""
    raise NotImplementedError("TODO 3: manipulability")


def singularity_alarm(theta1: float, theta2: float, threshold: float = 0.05) -> bool:
    """TODO 4 (S49): sigma_min이 임계값 아래면 경보를 반환하라."""
    raise NotImplementedError("TODO 4: singularity_alarm")
