"""네임스페이스 지정 가능 단순 구독자 (LAB-A4/A5)."""
import argparse
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--namespace", default="")
    parser.add_argument("--topic", default="status")
    parser.add_argument("--duration", type=float, default=6.0)
    args, _ = parser.parse_known_args()
    rclpy.init()
    node = Node("node_sub", namespace=args.namespace or None)
    qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE,
                     history=HistoryPolicy.KEEP_LAST, depth=50)
    received = []
    node.create_subscription(String, args.topic,
                             lambda m: received.append(m.data), qos)
    end = time.time() + args.duration
    try:
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(node, timeout_sec=0.05)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    print(f"RESULT namespace={args.namespace or '/'} topic={args.topic} "
          f"received={len(received)}", flush=True)
    node.destroy_node()
    rclpy.try_shutdown()
