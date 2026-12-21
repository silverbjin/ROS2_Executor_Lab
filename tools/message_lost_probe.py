"""message_lost 이벤트 재현 프로브 (LAB-A6 HOLD 후속).

pub/sub 두 모드. sub는 수신 건수, seq 결손(gap), message_lost
이벤트 total_count를 RESULT로 출력한다. 손실이 실제로 발생했는지
(gap>0)와 이벤트가 발화했는지를 분리해 기록하기 위함이다.
"""
import argparse
import time

import rclpy
from rclpy.duration import Duration
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

REL = {"best_effort": ReliabilityPolicy.BEST_EFFORT,
       "reliable": ReliabilityPolicy.RELIABLE}


def make_qos(args):
    kwargs = {}
    if args.lifespan_ms:
        kwargs["lifespan"] = Duration(nanoseconds=args.lifespan_ms * 1_000_000)
    history = (HistoryPolicy.KEEP_ALL if args.keep_all
               else HistoryPolicy.KEEP_LAST)
    return QoSProfile(reliability=REL[args.reliability], history=history,
                      depth=args.depth, **kwargs)


def run_pub(args):
    rclpy.init()
    node = Node("lost_probe_pub")
    pub = node.create_publisher(String, args.topic, make_qos(args))
    print(f"Ready pub topic={args.topic} rel={args.reliability} "
          f"depth={args.depth} rate={args.rate} count={args.count} "
          f"size={args.size} lifespan_ms={args.lifespan_ms}", flush=True)
    # 발견·매칭 예열: 구독자가 붙을 때까지 대기
    end = time.time() + args.warmup_sec
    while time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    pad = "x" * max(0, args.size)
    interval = 0.0 if args.rate <= 0 else 1.0 / args.rate
    next_t = time.time()
    for seq in range(1, args.count + 1):
        pub.publish(String(data=f"seq={seq} pad={pad}"))
        if interval:
            next_t += interval
            delay = next_t - time.time()
            if delay > 0:
                time.sleep(delay)
    print(f"DONE sent={args.count} topic={args.topic}", flush=True)
    end = time.time() + args.hold_sec
    while time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    node.destroy_node()
    rclpy.try_shutdown()


def run_sub(args):
    rclpy.init()
    node = Node("lost_probe_sub")
    state = {"received": 0, "last_seq": 0, "gap": 0, "lost_events": 0,
             "lost_total": 0}

    def on_lost(info):
        state["lost_events"] += 1
        state["lost_total"] = info.total_count
        print(f"ALARM event=message_lost topic={args.topic} "
              f"total_count={info.total_count} "
              f"total_count_change={info.total_count_change}", flush=True)

    def on_msg(msg):
        state["received"] += 1
        try:
            seq = int(msg.data.split()[0].split("=")[1])
        except (IndexError, ValueError):
            seq = 0
        if seq and state["last_seq"] and seq > state["last_seq"] + 1:
            state["gap"] += seq - state["last_seq"] - 1
        if seq > state["last_seq"]:
            state["last_seq"] = seq
        if args.process_ms:
            time.sleep(args.process_ms / 1000.0)

    events = SubscriptionEventCallbacks(message_lost=on_lost)
    node.create_subscription(String, args.topic, on_msg, make_qos(args),
                             event_callbacks=events)
    print(f"Ready sub topic={args.topic} rel={args.reliability} "
          f"depth={args.depth} keep_all={args.keep_all} "
          f"process_ms={args.process_ms} lifespan_ms={args.lifespan_ms}",
          flush=True)
    end = time.time() + args.duration
    try:
        while rclpy.ok() and time.time() < end:
            rclpy.spin_once(node, timeout_sec=0.02)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    print(f"RESULT topic={args.topic} received={state['received']} "
          f"last_seq={state['last_seq']} gap={state['gap']} "
          f"lost_events={state['lost_events']} "
          f"lost_total={state['lost_total']}", flush=True)
    node.destroy_node()
    rclpy.try_shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["pub", "sub"])
    parser.add_argument("--topic", default="/ch13_adv/lost_probe")
    parser.add_argument("--reliability", default="reliable", choices=list(REL))
    parser.add_argument("--depth", type=int, default=10)
    parser.add_argument("--keep-all", action="store_true")
    parser.add_argument("--lifespan-ms", type=int, default=0)
    parser.add_argument("--rate", type=float, default=0.0,
                        help="0이면 burst(간격 없이 발행)")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--size", type=int, default=0)
    parser.add_argument("--warmup-sec", type=float, default=3.0)
    parser.add_argument("--hold-sec", type=float, default=3.0)
    parser.add_argument("--duration", type=float, default=10.0)
    parser.add_argument("--process-ms", type=int, default=0)
    args, _ = parser.parse_known_args()
    if args.mode == "pub":
        run_pub(args)
    else:
        run_sub(args)


if __name__ == "__main__":
    main()
