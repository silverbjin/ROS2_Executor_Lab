"""로그 분석 (TODO 6, 슬라이드 S53)."""
from __future__ import annotations
import csv
from pathlib import Path


def analyze_sensor_csv(path: str | Path) -> dict:
    """TODO 6 (S53): 평균 전압, 최대 각도, 필터 지연 지표를 계산하라.

    힌트: adc_raw를 전압으로 환산한 평균, present_deg 최대,
    raw와 ema 열 차이 절댓값 평균을 구한다.
    """
    raise NotImplementedError("TODO 6: analyze_sensor_csv")
