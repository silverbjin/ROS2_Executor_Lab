"""2D 좌표 변환 판정 로직. ROS 없이도 시험할 수 있다.

TF2가 내부에서 하는 일의 2D 축소판이다. 변환은 (x, y, yaw)로 표현하고,
부모 프레임 기준 자식 프레임의 위치·자세를 뜻한다. 점을 옮길 때는
회전을 먼저 적용하고 병진을 더한다. 순서를 바꾸면 결과가 달라지며,
그 차이가 이 챕터의 핵심 오개념 중 하나다.
"""
import math

# 계약 고정값 (P03 데모 계약)
LIDAR_OFFSET = (0.3, 0.0)    # base_link -> lidar_link 병진 (m)
CAMERA_OFFSET = (0.2, 0.0)   # base_link -> camera_link 병진 (m)
OBSTACLE_POINT = (2.3, 0.0)  # lidar 기준 전방 2.3m


def apply_transform(transform, point):
    """transform=(x, y, yaw)인 자식 프레임의 점을 부모 프레임으로 옮긴다."""
    tx, ty, yaw = transform
    px, py = point
    cos_yaw, sin_yaw = math.cos(yaw), math.sin(yaw)
    return (tx + cos_yaw * px - sin_yaw * py,
            ty + sin_yaw * px + cos_yaw * py)


def compose(outer, inner):
    """outer(조부모->부모)와 inner(부모->자식)를 연쇄해 조부모->자식으로 만든다."""
    ox, oy, oyaw = outer
    ix, iy, iyaw = inner
    x, y = apply_transform(outer, (ix, iy))
    return (x, y, oyaw + iyaw)


def expected_obstacle_in_map(base_x, base_y, base_yaw_deg):
    """map=odom 항등 가정에서 장애물 점의 map 좌표를 손계산으로 구한다.

    TF2 lookup 결과와 대조하는 기준값이다. 두 값이 다르면 프레임 이름,
    변환 방향, 시점 중 하나가 잘못된 것이다.
    """
    base = (base_x, base_y, math.radians(base_yaw_deg))
    lidar = compose(base, (LIDAR_OFFSET[0], LIDAR_OFFSET[1], 0.0))
    return apply_transform(lidar, OBSTACLE_POINT)


def within_tolerance(actual, expected, tolerance_m=0.02):
    """실제 좌표가 기대 좌표의 허용 오차 안에 있는지 판정한다."""
    return (abs(actual[0] - expected[0]) <= tolerance_m
            and abs(actual[1] - expected[1]) <= tolerance_m)
