"""이산화 PID (TODO 1~2, 슬라이드 S37·S39)."""
from __future__ import annotations


class PID:
    def __init__(self, kp: float, ki: float, kd: float, dt: float,
                 output_min: float = -10.0, output_max: float = 10.0) -> None:
        self.kp, self.ki, self.kd, self.dt = kp, ki, kd, dt
        self.output_min, self.output_max = output_min, output_max
        self.integral = 0.0
        self.prev_error: float | None = None

    def step(self, reference: float, measurement: float) -> float:
        """TODO 1 (S37): 이산화 PID 한 스텝을 계산하라.

        힌트: 오차, 적분 누적, 미분(오차 변화율)을 구해
        kp*e + ki*integral + kd*derivative 를 출력 제한으로 자른다.
        TODO 2 (S39): 출력이 포화되고 오차가 같은 방향이면 적분을 멈춘다.
        """
        raise NotImplementedError("TODO 1-2: PID.step")
