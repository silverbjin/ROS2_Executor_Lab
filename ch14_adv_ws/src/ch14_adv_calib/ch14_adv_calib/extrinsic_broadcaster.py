"""LAB-A3: lidar 외인 오차를 주입/보정하며 TF 체인을 방송한다.

map -> odom -> base_link는 항등, base_link -> lidar_link에
yaw = yaw_error + correction 을 적용한다. 비교군:
  정상   --yaw-error-rad 0
  주입   --yaw-error-rad 0.03
  보정   --yaw-error-rad 0.03 --correction-rad -0.03
"""
import argparse
import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import TransformBroadcaster

from .rules import LIDAR_OFFSET_X_M


def make_transform(node, parent, child, x, y, z, yaw_rad):
    t = TransformStamped()
    t.header.stamp = node.get_clock().now().to_msg()
    t.header.frame_id = parent
    t.child_frame_id = child
    t.transform.translation.x = float(x)
    t.transform.translation.y = float(y)
    t.transform.translation.z = float(z)
    t.transform.rotation.z = math.sin(yaw_rad / 2.0)
    t.transform.rotation.w = math.cos(yaw_rad / 2.0)
    return t


class ExtrinsicBroadcaster(Node):
    def __init__(self, yaw_error_rad, correction_rad, x_error_m):
        super().__init__("extrinsic_broadcaster")
        self.lidar_yaw = yaw_error_rad + correction_rad
        self.lidar_x = LIDAR_OFFSET_X_M + x_error_m
        self.br = TransformBroadcaster(self)
        self.create_timer(0.1, self.on_timer)

    def on_timer(self):
        self.br.sendTransform([
            make_transform(self, "map", "odom", 0.0, 0.0, 0.0, 0.0),
            make_transform(self, "odom", "base_link", 0.0, 0.0, 0.0, 0.0),
            make_transform(self, "base_link", "lidar_link",
                           self.lidar_x, 0.0, 0.2, self.lidar_yaw),
        ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--yaw-error-rad", type=float, default=0.0)
    parser.add_argument("--correction-rad", type=float, default=0.0)
    parser.add_argument("--x-error-m", type=float, default=0.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = ExtrinsicBroadcaster(args.yaw_error_rad, args.correction_rad,
                                args.x_error_m)
    print(f"Ready extrinsic_broadcaster yaw_error_rad={args.yaw_error_rad} "
          f"correction_rad={args.correction_rad}", flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE extrinsic_broadcaster", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
