"""QoS 이벤트 모니터 — 알람 로그로 연결한다 (LAB-A6)."""
import argparse
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from std_msgs.msg import String

from ch13_adv_profile.stream_pub import add_qos_args, make_qos

from .rules import EVENT_ACTIONS


class EventMonitor(Node):
    def __init__(self, args):
        super().__init__("event_monitor")
        self.args = args
        self.received = 0
        self.alarms = []
        events = SubscriptionEventCallbacks(
            deadline=lambda info: self.alarm(
                "deadline_missed", f"total_count={info.total_count}"),
            incompatible_qos=lambda info: self.alarm(
                "incompatible_qos",
                f"total_count={info.total_count} "
                f"last_policy_kind={info.last_policy_kind}"),
            liveliness=lambda info: self.alarm(
                "liveliness_changed",
                f"alive_count={info.alive_count} "
                f"not_alive_count={info.not_alive_count}"),
            message_lost=lambda info: self.alarm(
                "message_lost", f"total_count={info.total_count}"),
        )
        self.sub = self.create_subscription(
            String, args.topic, self.on_msg, make_qos(args),
            event_callbacks=events)

    def alarm(self, kind, detail):
        self.alarms.append(kind)
        print(f"ALARM event={kind} topic={self.args.topic} {detail} "
              f"action={EVENT_ACTIONS[kind]}", flush=True)

    def on_msg(self, msg):
        self.received += 1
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
    node = EventMonitor(args)
    print(f"Ready monitor topic={args.topic} "
          f"reliability={args.reliability} depth={args.depth} "
          f"deadline_ms={args.deadline_ms} "
          f"liveliness_lease_ms={args.liveliness_lease_ms}", flush=True)
    end = time.time() + args.duration
    try:
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(node, timeout_sec=0.05)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    kinds = ",".join(sorted(set(node.alarms))) or "none"
    print(f"RESULT topic={args.topic} received={node.received} "
          f"alarms={len(node.alarms)} kinds={kinds}", flush=True)
    node.destroy_node()
    rclpy.try_shutdown()
