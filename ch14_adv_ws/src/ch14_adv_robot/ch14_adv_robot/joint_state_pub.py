"""팬틸트 조인트 상태를 발행한다. robot_state_publisher가 이를 받아
pan_link/tilt_link 동적 변환을 /tf로 방송한다 (LAB-A2)."""
import argparse
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from sensor_msgs.msg import JointState


class JointStatePub(Node):
    def __init__(self, pan_deg, tilt_deg, rate_hz):
        super().__init__("joint_state_pub")
        self.pan_rad = math.radians(pan_deg)
        self.tilt_rad = math.radians(tilt_deg)
        self.pub = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(1.0 / rate_hz, self.on_timer)

    def on_timer(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = ["pan_joint", "tilt_joint"]
        msg.position = [self.pan_rad, self.tilt_rad]
        self.pub.publish(msg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pan-deg", type=float, default=30.0)
    parser.add_argument("--tilt-deg", type=float, default=0.0)
    parser.add_argument("--rate-hz", type=float, default=10.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = JointStatePub(args.pan_deg, args.tilt_deg, args.rate_hz)
    print(f"Ready joint_state_pub pan_deg={args.pan_deg} "
          f"tilt_deg={args.tilt_deg}", flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE joint_state_pub", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
