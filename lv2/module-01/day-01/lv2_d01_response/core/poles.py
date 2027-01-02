"""Pole and stability calculations for LV2-D01."""

from __future__ import annotations

import numpy as np


def second_order_poles(omega_n: float, zeta: float) -> np.ndarray:
    """Return poles of ``omega_n^2 / (s^2 + 2*zeta*omega_n*s + omega_n^2)``."""
    if omega_n <= 0.0 or zeta < 0.0 or not np.isfinite([omega_n, zeta]).all():
        raise ValueError("omega_n must be positive and zeta must be non-negative")
    # 관련 슬라이드: S45
    # 힌트: 특성식의 근이 감쇠비 구간에 따라 실수 또는 켤레 복소수가 된다.
    raise NotImplementedError("TODO 6: second_order_poles")


def classify_poles(poles, tolerance: float = 1e-9) -> str:
    """Classify poles as stable, marginally stable or unstable."""
    values = np.asarray(poles, dtype=complex)
    if values.size == 0 or tolerance < 0.0:
        raise ValueError("poles must not be empty and tolerance must be non-negative")
    # 관련 슬라이드: S45
    # 힌트: 실수부의 부호와 허용 오차 안쪽인지를 먼저 구분한다.
    raise NotImplementedError("TODO 6: classify_poles")


def closed_loop_poles(kp: float) -> np.ndarray:
    """Return poles for plant ``1/[s(s+1)(s+3)]`` with proportional gain."""
    if not np.isfinite(kp):
        raise ValueError("kp must be finite")
    # 관련 슬라이드: S50
    # 힌트: 폐루프 특성식 계수를 차수 순서대로 배열한다.
    raise NotImplementedError("TODO 7: closed_loop_poles")
