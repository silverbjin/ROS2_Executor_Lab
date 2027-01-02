"""속도 PID와 watchdog (TODO 1~2, 슬라이드 S37·S39)."""
from __future__ import annotations


class VelocityPID:
    def __init__(self, kp: float, ki: float, kd: float, dt: float,
                 output_limit: float = 100.0) -> None:
        self.kp, self.ki, self.kd, self.dt = kp, ki, kd, dt
        self.output_limit = output_limit
        self.integral = 0.0
        self.prev_error: float | None = None

    def step(self, goal: float, present: float) -> float:
        """TODO 1 (S37): 속도 PID 한 스텝을 계산하라.

        힌트: D03 이산화 PID와 anti-windup을 재사용하고 출력 제한을 적용한다.
        """
        raise NotImplementedError("TODO 1: VelocityPID.step")


def watchdog_expired(last_command_time: float, now: float, timeout_sec: float = 0.5) -> bool:
    """TODO 2 (S39): 마지막 명령에서 timeout이 지났는지 판정하라."""
    raise NotImplementedError("TODO 2: watchdog_expired")


def clamp_goal(goal: float, limit: float) -> float:
    """TODO 5 (S50): 목표값을 제한 범위로 자르라."""
    raise NotImplementedError("TODO 5: clamp_goal")
