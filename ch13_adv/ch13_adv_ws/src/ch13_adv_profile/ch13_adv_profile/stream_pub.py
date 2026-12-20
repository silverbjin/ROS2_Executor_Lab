"""주기·크기·QoS 가변 합성 스트림 발행자 (LAB-A1/A2/A5/A6/A7 공용)."""
import argparse
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import (DurabilityPolicy, HistoryPolicy, LivelinessPolicy,
                       QoSProfile, ReliabilityPolicy)
from std_msgs.msg import String

REL = {"best_effort": ReliabilityPolicy.BEST_EFFORT,
       "reliable": ReliabilityPolicy.RELIABLE}
DUR = {"volatile": DurabilityPolicy.VOLATILE,
       "transient_local": DurabilityPolicy.TRANSIENT_LOCAL}


def make_qos(args):
    kwargs = {}
    if args.deadline_ms:
        kwargs["deadline"] = Duration(
            nanoseconds=args.deadline_ms * 1_000_000)
    if args.liveliness_lease_ms:
        kwargs["liveliness"] = LivelinessPolicy.AUTOMATIC
        kwargs["liveliness_lease_duration"] = Duration(
            nanoseconds=args.liveliness_lease_ms * 1_000_000)
    return QoSProfile(reliability=REL[args.reliability],
                      durability=DUR[args.durability],
                      history=HistoryPolicy.KEEP_LAST, depth=args.depth,
                      **kwargs)


def add_qos_args(parser):
    parser.add_argument("--reliability", default="best_effort",
                        choices=list(REL))
    parser.add_argument("--durability", default="volatile", choices=list(DUR))
    parser.add_argument("--depth", type=int, default=10)
    parser.add_argument("--deadline-ms", type=int, default=0)
    parser.add_argument("--liveliness-lease-ms", type=int, default=0)


class StreamPub(Node):
    def __init__(self, args):
        super().__init__("stream_pub")
        self.args = args
        self.pub = self.create_publisher(String, args.topic, make_qos(args))
        self.seq = 0
        # 발견·매칭이 끝난 뒤 발행 시작 (컨테이너 발견 지연 실측 대응)
        self.start_at = time.time() + args.warmup_sec
        self.timer = self.create_timer(1.0 / args.rate, self.on_timer)
        self.done_at = None

    def on_timer(self):
        if time.time() < self.start_at:
            return
        if self.seq >= self.args.count:
            if self.done_at is None:
                self.done_at = time.time()
                print(f"DONE sent={self.seq} topic={self.args.topic}",
                      flush=True)
            return
        self.seq += 1
        pad = "x" * max(0, self.args.size)
        self.pub.publish(String(
            data=f"seq={self.seq} t={time.time():.6f} pad={pad}"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="/ch13_adv/stream")
    parser.add_argument("--rate", type=float, default=20.0)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--size", type=int, default=0)
    parser.add_argument("--warmup-sec", type=float, default=0.0,
                        help="발행 시작 전 발견 예열 시간")
    parser.add_argument("--hold-sec", type=float, default=0.0,
                        help="발행 완료 후 노드를 유지하는 시간(침묵 재현)")
    add_qos_args(parser)
    args, _ = parser.parse_known_args()
    rclpy.init()
    node = StreamPub(args)
    print(f"Ready topic={args.topic} rate={args.rate} count={args.count} "
          f"reliability={args.reliability} durability={args.durability} "
          f"depth={args.depth}", flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.05)
            if node.done_at and time.time() - node.done_at >= args.hold_sec:
                break
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
