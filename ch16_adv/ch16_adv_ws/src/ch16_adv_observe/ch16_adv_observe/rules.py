"""ROS 독립 판정 로직 (LAB-A1/A2/A4/A6/A8). 단위 테스트 대상."""
import math
import statistics

REPRO_REQUIRED = ("symptom", "condition", "input", "expected", "actual", "removed_variables")


def validate_repro_spec(spec):
    """재현 명세에서 빠진 항목 목록을 돌려준다. 빈 목록이면 완성."""
    missing = []
    for key in REPRO_REQUIRED:
        value = spec.get(key)
        if value is None or (isinstance(value, (str, list)) and len(value) == 0):
            missing.append(key)
    return missing


def regression_verdict(received, min_count):
    return received >= min_count


def log_policy_ok(info_lines, seconds, max_rate, error_present):
    """로그 정책 판정: 정보 로그율 상한 + ERROR 이벤트 누락 0."""
    if seconds <= 0:
        raise ValueError("seconds must be positive")
    return error_present and (info_lines / seconds) <= max_rate


def jitter_stats(intervals):
    """수신 간격 분포 요약. 평균만 보지 않고 최대·표준편차를 함께 본다."""
    if not intervals:
        raise ValueError("intervals must not be empty")
    return {
        "count": len(intervals),
        "mean": statistics.fmean(intervals),
        "max": max(intervals),
        "stdev": statistics.pstdev(intervals) if len(intervals) > 1 else 0.0,
    }


def timing_anomaly(intervals, nominal_period, factor=3.0):
    """최대 간격이 공칭 주기의 factor배를 넘으면 타이밍 이상으로 판정."""
    stats = jitter_stats(intervals)
    return stats["max"] > nominal_period * factor


def compute_stop_distance(v, decel):
    """본편 정지거리 공식. 경계: v=0 -> 0, 음수 속도·decel<=0·비유한 -> 오류."""
    if not (math.isfinite(v) and math.isfinite(decel)):
        raise ValueError("non-finite input")
    if v < 0 or decel <= 0:
        raise ValueError("v must be >= 0 and decel > 0")
    return v * v / (2.0 * decel)
