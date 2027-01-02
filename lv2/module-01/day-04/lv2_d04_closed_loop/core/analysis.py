"""계단 지표와 외란 복구 분석 (TODO 3~4·6, 슬라이드 S48·S49·S53)."""
from __future__ import annotations
import csv
from pathlib import Path


def step_metrics(times: list[float], values: list[float], goal: float) -> dict:
    """TODO 3 (S48): 오버슈트·정착시간·정상상태 오차를 계산하라.

    힌트: 정착은 최종 목표 ±2% 밴드 안에 머무는 첫 시각이다.
    """
    raise NotImplementedError("TODO 3: step_metrics")


def recovery_time(times: list[float], values: list[float], goal: float,
                  disturbance_time: float, band_ratio: float = 0.05) -> float | None:
    """TODO 4 (S49): 외란 뒤 목표 밴드로 복귀하는 시간을 계산하라."""
    raise NotImplementedError("TODO 4: recovery_time")


def analyze_closed_loop_csv(path: str | Path) -> dict:
    """TODO 6 (S53): CSV에서 지표와 판정을 계산하라."""
    raise NotImplementedError("TODO 6: analyze_closed_loop_csv")
