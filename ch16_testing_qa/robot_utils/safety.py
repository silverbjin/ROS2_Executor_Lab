"""ROS 2 독립 순수 함수. 실제 안전 정지 제어기는 아니다."""
import math


def compute_stop_distance(v: float, decel: float = 1.5) -> float:
    """v[m/s] >= 0, decel[m/s²] > 0일 때 이상적 제동거리[m]."""
    if not (math.isfinite(v) and math.isfinite(decel)):
        raise ValueError("입력은 유한한 수여야 합니다.")
    if v < 0 or decel <= 0:
        raise ValueError("속도는 0 이상, 감속도는 양수여야 합니다.")
    return v * v / (2.0 * decel)
