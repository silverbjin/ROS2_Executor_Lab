"""측정 시점 vs 현재 시점 lookup 차이 판정 로직. ROS 없이 시험한다."""

SPEED_MPS = 0.5   # 이동 모드 broadcaster 속도 (m/s)
WAIT_S = 2.0      # 기준 시각 기록 후 대기 (s)
TOLERANCE_M = 0.25


def expected_diff(speed_mps=SPEED_MPS, wait_s=WAIT_S):
    """시점 차이로 생기는 좌표 차이의 기대값. 속도 x 대기 시간이다."""
    return speed_mps * wait_s


def judge_diff(diff_m, speed_mps=SPEED_MPS, wait_s=WAIT_S,
               tolerance_m=TOLERANCE_M):
    """실제 차이가 기대값 근처인지 판정한다.

    차이가 0에 가까우면 과거 시점 조회가 현재값으로 대체된 것이므로
    FAIL이다. 발견·스케줄링 지연만큼의 오차는 허용한다.
    """
    return abs(diff_m - expected_diff(speed_mps, wait_s)) <= tolerance_m
