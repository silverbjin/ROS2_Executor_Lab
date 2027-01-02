"""Quintic 궤적 (TODO 1~2, 슬라이드 S37·S39)."""
from __future__ import annotations


def quintic_coefficients(start: float, goal: float, duration: float) -> tuple[float, ...]:
    """TODO 1 (S37): 양끝 속도·가속도 0 조건의 5차 계수를 반환하라."""
    raise NotImplementedError("TODO 1: quintic_coefficients")


def quintic_state(start: float, goal: float, duration: float,
                  time_s: float) -> tuple[float, float, float]:
    """TODO 1 (S37): 위치·속도·가속도를 반환하라."""
    raise NotImplementedError("TODO 1: quintic_state")


def quintic_peaks(start: float, goal: float, duration: float) -> tuple[float, float]:
    """TODO 2 (S39): 최대 속도와 최대 가속도를 반환하라."""
    raise NotImplementedError("TODO 2: quintic_peaks")
