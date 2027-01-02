"""센서 환산과 필터 (TODO 3~5, 슬라이드 S48·S49·S50)."""
from __future__ import annotations


def adc_to_voltage(raw: int, bits: int = 12, vref: float = 3.3) -> float:
    """TODO 3 (S48): ADC 값을 전압으로 환산하라.

    힌트: 최대 카운트는 2**bits - 1 이다.
    """
    raise NotImplementedError("TODO 3: adc_to_voltage")


def encoder_angle_deg(count: float, counts_per_rev: float = 4096.0) -> float:
    """TODO 4 (S49): 엔코더 카운트를 각도로 환산하라."""
    raise NotImplementedError("TODO 4: encoder_angle_deg")


def encoder_rpm(delta_count: float, dt_sec: float, counts_per_rev: float = 4096.0) -> float:
    """TODO 4 (S49): 카운트 변화로 RPM을 계산하라."""
    raise NotImplementedError("TODO 4: encoder_rpm")


def moving_average(values: list[float], window: int) -> list[float]:
    """TODO 5 (S50): 이동평균 필터를 적용하라."""
    raise NotImplementedError("TODO 5: moving_average")


def ema(values: list[float], alpha: float) -> list[float]:
    """TODO 5 (S50): EMA 필터를 적용하라. 힌트: y = alpha*x + (1-alpha)*y_prev."""
    raise NotImplementedError("TODO 5: ema")
