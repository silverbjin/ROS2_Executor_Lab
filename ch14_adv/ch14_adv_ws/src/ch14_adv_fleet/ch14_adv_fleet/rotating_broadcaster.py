"""LAB-A5/A6/A7 공용: 일정 속도로 회전하는 로봇 TF를 방송한다.

--stamp-offset-sec 로 헤더 스탬프를 실제보다 과거로 밀어 센서 시계
오프셋을 주입할 수 있다. 오프셋 -0.4 s이면 현재 시점 조회가 외삽
예외로 실패한다. --rate-hz 를 낮추면 LAB-A7 주기 저하를 재현한다.
"""
import argparse
import math
import time

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from .rules import OMEGA_RAD_S


def make_transform(stamp, parent, child, x, y, z, yaw_rad):
    t = TransformStamped()
    t.header.stamp = stamp
    t.header.frame_id = parent
    t.child_frame_id = child
    t.transform.translation.x = float(x)
    t.transform.translation.y = float(y)
    t.transform.translation.z = float(z)
    t.transform.rotation.z = math.sin(yaw_rad / 2.0)
    t.transform.rotation.w = math.cos(yaw_rad / 2.0)
    return t


class RotatingBroadcaster(Node):
    def __init__(self, omega, rate_hz, stamp_offset_sec):
        super().__init__("rotating_broadcaster")
        self.omega = omega
        self.stamp_offset = Duration(seconds=stamp_offset_sec)
        self.started = time.monotonic()
        now = self.get_clock().now().to_msg()
        self.static_br = StaticTransformBroadcaster(self)
        self.static_br.sendTransform([
            make_transform(now, "map", "odom", 0.0, 0.0, 0.0, 0.0),
            make_transform(now, "base_link", "lidar_link", 0.3, 0.0, 0.2, 0.0),
        ])
        self.br = TransformBroadcaster(self)
        self.create_timer(1.0 / rate_hz, self.on_timer)

    def on_timer(self):
        yaw = self.omega * (time.monotonic() - self.started)
        stamp = (self.get_clock().now() + self.stamp_offset).to_msg()
        self.br.sendTransform(
            make_transform(stamp, "odom", "base_link", 0.0, 0.0, 0.0, yaw))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--omega", type=float, default=OMEGA_RAD_S)
    parser.add_argument("--rate-hz", type=float, default=10.0)
    parser.add_argument("--stamp-offset-sec", type=float, default=0.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = RotatingBroadcaster(args.omega, args.rate_hz,
                               args.stamp_offset_sec)
    print(f"Ready rotating_broadcaster omega={args.omega} "
          f"rate_hz={args.rate_hz} stamp_offset_sec={args.stamp_offset_sec}",
          flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE rotating_broadcaster", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
