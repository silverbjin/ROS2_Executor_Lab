"""LAB-A3 외인 오차 예측·보정 판정 로직. ROS 없이 시험한다.

각도 오차 a(rad)로 거리 d(m) 앞 점이 틀어지는 양은 현(chord) 길이
2*d*sin(a/2)이며, 작은 각에서는 a*d로 근사된다. 계약 고정값은
a=0.03 rad, d=10 m -> 예측 오차 0.300 m다.
"""
import math

YAW_ERROR_RAD = 0.03        # 주입하는 lidar yaw 외인 오차
OBSTACLE_DISTANCE_M = 10.0  # lidar 기준 전방 거리
LIDAR_OFFSET_X_M = 0.3      # base_link -> lidar_link 병진
ERROR_TOLERANCE_M = 0.03    # 예측식 일치 허용 오차
CORRECTED_MAX_M = 0.02      # 보정 후 허용 잔차


def predicted_error_m(yaw_error_rad=YAW_ERROR_RAD,
                      distance_m=OBSTACLE_DISTANCE_M):
    """각도 오차가 만드는 위치 오차 크기(현 길이)."""
    return 2.0 * distance_m * math.sin(abs(yaw_error_rad) / 2.0)


def nominal_point():
    """오차 없을 때 map 기준 장애물 좌표 (base 항등 가정)."""
    return (LIDAR_OFFSET_X_M + OBSTACLE_DISTANCE_M, 0.0)


def point_error_m(measured, nominal=None):
    """측정 좌표와 정상 좌표 사이 거리."""
    nx, ny = nominal if nominal is not None else nominal_point()
    return math.hypot(measured[0] - nx, measured[1] - ny)


def judge_injected(measured):
    """주입 오차가 예측식과 일치하는지 판정한다."""
    return abs(point_error_m(measured) - predicted_error_m()) <= ERROR_TOLERANCE_M


def judge_corrected(measured):
    """보정 후 잔차가 허용 범위인지 판정한다."""
    return point_error_m(measured) <= CORRECTED_MAX_M


def required_correction_rad(measured_y_m,
                            distance_m=OBSTACLE_DISTANCE_M):
    """측정된 횡방향 오차에서 역산한 보정 각도. 부호가 핵심이다:
    점이 +y로 틀어졌으면 보정은 음의 yaw다."""
    return -math.atan2(measured_y_m, distance_m)
