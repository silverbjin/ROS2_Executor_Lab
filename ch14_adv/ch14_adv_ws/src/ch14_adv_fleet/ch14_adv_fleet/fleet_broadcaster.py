"""LAB-A4: 2로봇 TF 분리 vs 이름 공유(간섭 재현).

separated: robot1/base_link, robot2/base_link 로 프레임 이름을 나눈다.
shared: 두 로봇이 같은 base_link/lidar_link 이름을 번갈아 발행해
lookup 결과가 0.3 m와 5.3 m 사이를 오가는 간섭 증상을 재현한다.
토픽(/tf)은 하나여도 프레임 이름이 다르면 분리된다는 것이 핵심이다.
"""
import argparse
import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from .rules import frame_name

ROBOTS = (("robot1", 0.0), ("robot2", 5.0))  # (네임스페이스, base x)


def make_transform(node, parent, child, x, y, z, yaw_rad=0.0):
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


class FleetBroadcaster(Node):
    def __init__(self, mode, rate_hz):
        super().__init__("fleet_broadcaster")
        self.mode = mode
        self.tick = 0
        self.static_br = StaticTransformBroadcaster(self)
        self.static_br.sendTransform(
            make_transform(self, "map", "odom", 0.0, 0.0, 0.0))
        self.br = TransformBroadcaster(self)
        self.create_timer(1.0 / rate_hz, self.on_timer)

    def robot_transforms(self, namespace, base_x):
        prefix = namespace if self.mode == "separated" else ""
        base = frame_name(prefix, "base_link")
        lidar = frame_name(prefix, "lidar_link")
        return [make_transform(self, "odom", base, base_x, 0.0, 0.0),
                make_transform(self, base, lidar, 0.3, 0.0, 0.2)]

    def on_timer(self):
        robots = list(ROBOTS)
        if self.tick % 2 == 1:
            robots.reverse()  # 공유 모드에서 마지막 발행자가 번갈아 바뀐다
        for namespace, base_x in robots:
            self.br.sendTransform(self.robot_transforms(namespace, base_x))
        self.tick += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["separated", "shared"],
                        default="separated")
    parser.add_argument("--rate-hz", type=float, default=10.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = FleetBroadcaster(args.mode, args.rate_hz)
    print(f"Ready fleet_broadcaster mode={args.mode}", flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE fleet_broadcaster", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
