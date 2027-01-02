"""CSV log analysis for LV2-D01."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from core.response import response_metrics


def analyze_log_csv(path: str | Path) -> dict[str, float | int | str]:
    """Analyze a D01 CSV log with time, reference and output columns."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    # 관련 슬라이드: S53
    # 힌트: CSV 열을 시간 순서로 읽고, 지표 계산 뒤 마지막 구간의 진폭 변화를 본다.
    raise NotImplementedError("TODO 8: analyze_log_csv")
