"""수신율·데이터 나이 측정 구독자 (LAB-A1/A2/A5/A7 공용)."""
import argparse
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String

from .rules import parse_payload, summarize
from .stream_pub import add_qos_args, make_qos


class StreamSub(Node):
    def __init__(self, args):
        super().__init__("stream_sub")
        self.args = args
        self.seqs = []
        self.ages = []
        self.sub = self.create_subscription(
            String, args.topic, self.on_msg, make_qos(args))

    def on_msg(self, msg):
        seq, t = parse_payload(msg.data)
        if seq is not None:
            self.seqs.append(seq)
        if t is not None:
            self.ages.append((time.time() - t) * 1000.0)
        if self.args.process_ms:
            time.sleep(self.args.process_ms / 1000.0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", default="/ch13_adv/stream")
    parser.add_argument("--duration", type=float, default=8.0)
    parser.add_argument("--process-ms", type=int, default=0)
    add_qos_args(parser)
    args, _ = parser.parse_known_args()
    rclpy.init()
    node = StreamSub(args)
    print(f"Ready topic={args.topic} reliability={args.reliability} "
          f"durability={args.durability} depth={args.depth}", flush=True)
    end = time.time() + args.duration
    try:
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(node, timeout_sec=0.05)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    s = summarize(node.ages, len(node.seqs))
    unique = len(set(node.seqs))
    max_seq = max(node.seqs) if node.seqs else 0
    print(f"RESULT topic={args.topic} received={len(node.seqs)} "
          f"unique={unique} max_seq={max_seq} "
          f"mean_age_ms={s['mean_age_ms']:.1f} "
          f"p95_age_ms={s['p95_age_ms']:.1f} stale={s['stale']}",
          flush=True)
    node.destroy_node()
    rclpy.try_shutdown()
