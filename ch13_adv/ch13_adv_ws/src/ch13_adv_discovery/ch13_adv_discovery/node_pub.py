"""네임스페이스 지정 가능 단순 발행자 (LAB-A4/A5)."""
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
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--rate", type=float, default=10.0)
    parser.add_argument("--warmup-sec", type=float, default=0.0)
    args, _ = parser.parse_known_args()
    rclpy.init()
    node = Node("node_pub", namespace=args.namespace or None)
    qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE,
                     history=HistoryPolicy.KEEP_LAST, depth=50)
    pub = node.create_publisher(String, args.topic, qos)
    seq = 0
    warm_end = time.time() + args.warmup_sec
    while rclpy.ok() and time.time() < warm_end:
        rclpy.spin_once(node, timeout_sec=0.05)
    try:
        while rclpy.ok() and seq < args.count:
            seq += 1
            pub.publish(String(data=f"seq={seq} t={time.time():.6f}"))
            rclpy.spin_once(node, timeout_sec=1.0 / args.rate)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    print(f"DONE sent={seq} namespace={args.namespace or '/'} "
          f"topic={args.topic}", flush=True)
    node.destroy_node()
    rclpy.try_shutdown()
