"""LV2-D02 로그 분석 (TODO 7, 슬라이드 S53)."""
from __future__ import annotations

import csv
from pathlib import Path


def analyze_log_csv(path: str | Path) -> dict:
    """CSV 로그에서 이벤트 수·평균 듀티·최대 위치 오차를 계산한다.

    TODO 7 (S53): 로그 지표를 계산하라.
    힌트: button_event 행 수, pwm_duty 평균,
    goal_deg와 present_deg 차이의 절댓값 최대를 구한다.
    """
    raise NotImplementedError("TODO 7: analyze_log_csv")
