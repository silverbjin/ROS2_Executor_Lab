"""LAB-A4/A5 판정 로직. ROS 없이 시험한다.

다중 로봇 분리는 토픽 네임스페이스가 아니라 프레임 이름 접두사가
결정한다. 스탬프 오프셋 오차는 회전 속도 x 오프셋이다.
"""

OMEGA_RAD_S = 0.5     # rotating_broadcaster 회전 속도
STAMP_WAIT_S = 0.4    # stamp_compare 대기 시간
DIFF_TOLERANCE_RAD = 0.06


def frame_name(namespace, frame):
    """네임스페이스 접두사가 붙은 프레임 이름. 빈 네임스페이스면 그대로."""
    namespace = namespace.strip("/")
    return f"{namespace}/{frame}" if namespace else frame


def stamp_yaw_error_rad(omega_rad_s=OMEGA_RAD_S, offset_s=STAMP_WAIT_S):
    """시점 차이/스탬프 오프셋이 만드는 yaw 오차."""
    return omega_rad_s * offset_s


def judge_yaw_diff(diff_rad):
    return abs(abs(diff_rad) - stamp_yaw_error_rad()) <= DIFF_TOLERANCE_RAD
