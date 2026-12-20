"""LAB-A5: 측정 시점 조회와 현재(최신) 시점 조회의 yaw 차이를 잰다.

회전 속도 0.5 rad/s, 대기 0.4 s이면 차이 0.20 rad가 기대값이다.
센서 측정값을 옮길 때는 측정 시점 변환을 써야 한다는 증거다.
rotating_broadcaster(오프셋 0)와 함께 실행한다.
"""
import math
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from tf2_ros import Buffer, TransformException, TransformListener

from .rules import STAMP_WAIT_S


def yaw_of(transform):
    q = transform.transform.rotation
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                      1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class StampCompare(Node):
    def __init__(self):
        super().__init__("stamp_compare")
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

    def lookup_yaw(self, stamp):
        transform = self.buffer.lookup_transform(
            "map", "lidar_link", stamp, timeout=Duration(seconds=2.0))
        return yaw_of(transform)

    def spin_for(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)


def main():
    rclpy.init()
    node = StampCompare()
    try:
        deadline = time.monotonic() + 15.0
        while True:
            try:
                node.lookup_yaw(rclpy.time.Time())
                break
            except TransformException:
                if time.monotonic() > deadline:
                    raise
                node.spin_for(0.2)
        node.spin_for(0.5)
        stamp_past = node.get_clock().now()
        node.spin_for(STAMP_WAIT_S)
        try:
            past_yaw = node.lookup_yaw(stamp_past)
            now_yaw = node.lookup_yaw(rclpy.time.Time())
        except TransformException as exc:
            print(f"LOOKUP_FAILED error={type(exc).__name__}: {exc}",
                  flush=True)
            return
        print(f"PAST_YAW={past_yaw:.3f}", flush=True)
        print(f"NOW_YAW={now_yaw:.3f}", flush=True)
        # yaw는 -pi~pi로 감기므로 차이를 같은 범위로 정규화한다.
        diff = math.atan2(math.sin(now_yaw - past_yaw),
                          math.cos(now_yaw - past_yaw))
        print(f"DIFF_YAW={diff:.3f}", flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
