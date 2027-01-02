"""Deterministic step-response calculations for LV2-D01."""

from __future__ import annotations

import numpy as np


def _validate_time(time: np.ndarray) -> np.ndarray:
    values = np.asarray(time, dtype=float)
    if values.ndim != 1 or len(values) < 2:
        raise ValueError("time must be a one-dimensional array with at least two samples")
    if not np.all(np.isfinite(values)) or np.any(values < 0.0):
        raise ValueError("time must contain finite, non-negative values")
    if np.any(np.diff(values) <= 0.0):
        raise ValueError("time must be strictly increasing")
    return values


def first_order_step(time, gain: float, tau: float, amplitude: float = 1.0) -> np.ndarray:
    """Return the step response of ``gain / (tau*s + 1)``."""
    time = _validate_time(time)
    if tau <= 0.0 or not np.isfinite([gain, tau, amplitude]).all():
        raise ValueError("gain, tau and amplitude must be finite and tau must be positive")
    # 관련 슬라이드: S21
    # 힌트: 최종값에 지수적으로 가까워지는 형태를 시간 배열 전체에 적용한다.
    raise NotImplementedError("TODO 1: first_order_step")


def second_order_step(time, omega_n: float, zeta: float, amplitude: float = 1.0) -> np.ndarray:
    """Return the unit-gain second-order step response."""
    time = _validate_time(time)
    if omega_n <= 0.0 or zeta < 0.0 or not np.isfinite([omega_n, zeta, amplitude]).all():
        raise ValueError("omega_n must be positive and zeta must be non-negative")
    # 관련 슬라이드: S30
    # 힌트: 감쇠비 구간마다 응답 형태가 다르므로 세 경우를 나누어 생각한다.
    raise NotImplementedError("TODO 2: second_order_step")


def response_metrics(time, response, reference: float = 1.0, settling_band: float = 0.02) -> dict[str, float]:
    """Measure rise time, overshoot, peak time, settling time and final error."""
    time = _validate_time(time)
    response = np.asarray(response, dtype=float)
    if response.shape != time.shape or not np.all(np.isfinite(response)):
        raise ValueError("response must match time and contain finite values")
    if reference == 0.0 or settling_band <= 0.0:
        raise ValueError("reference must be non-zero and settling_band must be positive")
    # 관련 슬라이드: S33
    # 힌트: 최종값 기준 비율로 상승 구간, 최대값, 밴드 이탈 마지막 시점을 찾는다.
    raise NotImplementedError("TODO 3: response_metrics")
