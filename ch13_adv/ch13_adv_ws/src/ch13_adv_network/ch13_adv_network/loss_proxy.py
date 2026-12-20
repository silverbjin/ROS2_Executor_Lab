"""애플리케이션 계층 손실·지연 프록시 (LAB-A2).

실제망 대신 결정적 패턴으로 드롭하고, 지연 큐로 늦게 전달한다.
--retry-ms를 주면 드롭된 메시지를 그 시간 뒤 재전달해 Reliable 재전송의
지연 효과를 모사한다(실제 DDS 타이밍과 동일하다는 주장이 아니다).
"""
import argparse
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

from ch13_adv_profile.rules import parse_payload

from .rules import deterministic_drop


class LossProxy(Node):
    def __init__(self, args):
        super().__init__("loss_proxy")
        self.args = args
        in_qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE,
                            history=HistoryPolicy.KEEP_LAST, depth=50)
        out_qos = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT,
                             history=HistoryPolicy.KEEP_LAST, depth=50)
        self.pub = self.create_publisher(String, args.out_topic, out_qos)
        self.sub = self.create_subscription(
            String, args.in_topic, self.on_msg, in_qos)
        self.queue = []  # (release_time, data)
        self.forwarded = self.dropped = self.retried = 0
        self.timer = self.create_timer(0.005, self.on_timer)

    def on_msg(self, msg):
        seq, _ = parse_payload(msg.data)
        now = time.time()
        if seq is not None and deterministic_drop(seq, self.args.drop_pct):
            if self.args.retry_ms:
                self.queue.append(
                    (now + self.args.retry_ms / 1000.0, msg.data))
                self.retried += 1
            else:
                self.dropped += 1
            return
        self.queue.append((now + self.args.delay_ms / 1000.0, msg.data))

    def on_timer(self):
        now = time.time()
        ready = [item for item in self.queue if item[0] <= now]
        self.queue = [item for item in self.queue if item[0] > now]
        for _, data in ready:
            self.pub.publish(String(data=data))
            self.forwarded += 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in-topic", default="/ch13_adv/raw")
    parser.add_argument("--out-topic", default="/ch13_adv/stream")
    parser.add_argument("--drop-pct", type=int, default=30)
    parser.add_argument("--delay-ms", type=int, default=50)
    parser.add_argument("--retry-ms", type=int, default=0)
    args, _ = parser.parse_known_args()
    rclpy.init()
    node = LossProxy(args)
    print(f"Ready proxy {args.in_topic} -> {args.out_topic} "
          f"drop_pct={args.drop_pct} delay_ms={args.delay_ms} "
          f"retry_ms={args.retry_ms}", flush=True)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE forwarded={node.forwarded} dropped={node.dropped} "
              f"retried={node.retried}", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
