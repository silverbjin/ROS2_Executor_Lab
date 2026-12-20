"""LAB-A7: Nav2가 요구하는 TF 조건을 수치로 점검한다.

관찰 창(window) 동안 /tf에서 odom->base_link 발행 주기와 최신 변환
나이, map->odom->base_link 체인 연결을 측정해 HEALTH 한 줄로 보고한다.
기준: 주기 5 Hz 이상, 나이 0.5 s 이하, 체인 연결 (rules.py 계약값).
"""
import argparse
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_msgs.msg import TFMessage
from tf2_ros import Buffer, TransformException, TransformListener

from .rules import MAX_AGE_S, MIN_RATE_HZ, health_verdict


class HealthCheck(Node):
    def __init__(self, parent, child):
        super().__init__("health_check")
        self.parent = parent
        self.child = child
        self.count = 0
        self.latest_stamp_ns = None
        self.create_subscription(TFMessage, "/tf", self.on_tf, 50)
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

    def on_tf(self, msg):
        for transform in msg.transforms:
            if (transform.header.frame_id == self.parent
                    and transform.child_frame_id == self.child):
                self.count += 1
                stamp = transform.header.stamp
                self.latest_stamp_ns = stamp.sec * 10**9 + stamp.nanosec

    def chain_connected(self):
        try:
            self.buffer.lookup_transform("map", "odom", rclpy.time.Time(),
                                         timeout=Duration(seconds=0.5))
            self.buffer.lookup_transform("odom", "base_link",
                                         rclpy.time.Time(),
                                         timeout=Duration(seconds=0.5))
            return True
        except TransformException:
            return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", type=float, default=3.0)
    parser.add_argument("--parent", default="odom")
    parser.add_argument("--child", default="base_link")
    parser.add_argument("--min-rate-hz", type=float, default=MIN_RATE_HZ)
    parser.add_argument("--max-age-s", type=float, default=MAX_AGE_S)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = HealthCheck(args.parent, args.child)
    try:
        # 발견 지연이 주기 측정을 깎지 않도록 1 s 예열 후 계수를 리셋한다.
        warm_end = time.monotonic() + 1.0
        while time.monotonic() < warm_end:
            rclpy.spin_once(node, timeout_sec=0.05)
        node.count = 0
        end = time.monotonic() + args.window
        while time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.05)
        rate_hz = node.count / args.window
        if node.latest_stamp_ns is None:
            age_s = float("inf")
        else:
            age_s = (node.get_clock().now().nanoseconds
                     - node.latest_stamp_ns) / 1e9
        chain = node.chain_connected()
        ok, reasons = health_verdict(rate_hz, age_s, chain,
                                     args.min_rate_hz, args.max_age_s)
        age_text = f"{age_s:.3f}" if age_s != float("inf") else "inf"
        print(f"HEALTH edge={args.parent}->{args.child} "
              f"rate_hz={rate_hz:.2f} age_s={age_text} "
              f"chain_ok={str(chain).lower()} "
              f"verdict={'PASS' if ok else 'FAIL'} "
              f"reasons={','.join(reasons) if reasons else 'none'}",
              flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
