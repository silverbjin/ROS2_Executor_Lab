"""인자로 고른 Durability로 지도 상태를 구독한다.

발행이 끝난 뒤에 띄우는 것이 핵심이다. transient_local이면 보관된
메시지를 받고, volatile이면 다음 발행이 있을 때까지 아무것도 받지 못한다.
"""
import argparse

import rclpy
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.utilities import remove_ros_args
from std_msgs.msg import String

from .rules import STATE_DEPTH

DURABILITY = {'volatile': DurabilityPolicy.VOLATILE,
              'transient_local': DurabilityPolicy.TRANSIENT_LOCAL}


class StateSubscriber(Node):
    def __init__(self, durability):
        super().__init__('state_sub', namespace='/ch13')
        self.received = 0
        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DURABILITY[durability],
            history=HistoryPolicy.KEEP_LAST,
            depth=STATE_DEPTH,
        )
        events = SubscriptionEventCallbacks(
            incompatible_qos=self.on_incompatible_qos)
        self.subscription = self.create_subscription(
            String, 'map_state', self.on_state, qos, event_callbacks=events)

    def on_state(self, msg):
        self.received += 1
        print(f'RX {self.received} {msg.data}', flush=True)

    def on_incompatible_qos(self, info):
        print(f'INCOMPATIBLE_QOS total_count={info.total_count} '
              f'last_policy_kind={info.last_policy_kind}', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('durability', choices=['volatile', 'transient_local'])
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = StateSubscriber(args.durability)
    print(f'Ready /ch13/map_state durability={args.durability}', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        print(f'DONE received={node.received}', flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
