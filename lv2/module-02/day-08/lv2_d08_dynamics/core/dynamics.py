"""동역학·제어·추종 시뮬레이션 (TODO 3~5, 슬라이드 S48·S49·S50)."""
from __future__ import annotations

MASS, LENGTH, GRAVITY, INERTIA = 1.0, 0.25, 9.81, 0.08


def gravity_torque(theta: float) -> float:
    """TODO 3 (S48): 단진자 중력 토크를 계산하라."""
    raise NotImplementedError("TODO 3: gravity_torque")


def control_torque(reference: float, theta: float, theta_dot: float,
                   kp: float = 8.0, kd: float = 1.2,
                   gravity_compensation: bool = False) -> float:
    """TODO 4 (S49): PD(+중력 보상) 토크를 계산하라."""
    raise NotImplementedError("TODO 4: control_torque")


def simulate_tracking(command: str, gravity_compensation: bool,
                      duration: float = 3.0, dt: float = 0.002) -> float:
    """TODO 5 (S50): 추종 시뮬레이션을 수행하고 RMS 오차를 반환하라."""
    raise NotImplementedError("TODO 5: simulate_tracking")
