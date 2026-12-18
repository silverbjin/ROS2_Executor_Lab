"""인자로 고른 Reliability로 스캔 요약을 구독한다.

reliable로 띄우면 Best-Effort 발행자와 연결되지 않아 수신이 0건이 된다.
그 실패를 눈으로 확인하는 것이 이 노드의 목적이다.
"""
import argparse

import rclpy
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.utilities import remove_ros_args
from std_msgs.msg import String

from .rules import SENSOR_DEPTH

RELIABILITY = {'best_effort': ReliabilityPolicy.BEST_EFFORT,
               'reliable': ReliabilityPolicy.RELIABLE}


class SensorSubscriber(Node):
    def __init__(self, reliability):
        super().__init__('sensor_sub', namespace='/ch13')
        self.reliability = reliability
        self.received = 0
        qos = QoSProfile(
            reliability=RELIABILITY[reliability],
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=SENSOR_DEPTH,
        )
        # 연결이 막히면 콜백이 아예 오지 않으므로, 막혔다는 사건 자체를 찍는다.
        events = SubscriptionEventCallbacks(
            incompatible_qos=self.on_incompatible_qos)
        self.subscription = self.create_subscription(
            String, 'scan_summary', self.on_scan, qos, event_callbacks=events)

    def on_scan(self, msg):
        self.received += 1
        print(f'RX {self.received} {msg.data}', flush=True)

    def on_incompatible_qos(self, info):
        print(f'INCOMPATIBLE_QOS total_count={info.total_count} '
              f'last_policy_kind={info.last_policy_kind}', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('reliability', choices=['reliable', 'best_effort'])
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = SensorSubscriber(args.reliability)
    print(f'Ready /ch13/scan_summary reliability={args.reliability}', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # 종료 시 누적 수신을 남겨야 0건이었는지 증거로 쓸 수 있다.
        print(f'DONE received={node.received}', flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
