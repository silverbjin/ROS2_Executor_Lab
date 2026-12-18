"""deadline QoS 이벤트 콜백으로 heartbeat의 침묵을 감지한다.

메시지가 오지 않는 것은 콜백이 오지 않는 것과 같아서, 일반 수신
콜백만으로는 "조용함"을 알아챌 수 없다. 그래서 QoS 사건 콜백을 쓴다.
"""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.duration import Duration
from rclpy.event_handler import SubscriptionEventCallbacks
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

from .rules import DEADLINE_S


class WatchdogSubscriber(Node):
    def __init__(self):
        super().__init__('watchdog_sub', namespace='/ch13')
        self.received = 0
        self.missed = 0
        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            deadline=Duration(nanoseconds=int(DEADLINE_S * 1e9)),
        )
        events = SubscriptionEventCallbacks(
            deadline=self.on_deadline_missed,
            incompatible_qos=self.on_incompatible_qos)
        self.subscription = self.create_subscription(
            String, 'heartbeat', self.on_heartbeat, qos, event_callbacks=events)

    def on_heartbeat(self, msg):
        self.received += 1
        print(f'RX {self.received} {msg.data}', flush=True)

    def on_deadline_missed(self, info):
        self.missed = info.total_count
        print(f'DEADLINE_MISSED total_count={info.total_count} '
              f'change={info.total_count_change}', flush=True)

    def on_incompatible_qos(self, info):
        print(f'INCOMPATIBLE_QOS total_count={info.total_count} '
              f'last_policy_kind={info.last_policy_kind}', flush=True)


def main():
    rclpy.init()
    node = WatchdogSubscriber()
    print(f'Ready /ch13/heartbeat deadline={DEADLINE_S}s '
          f'qos_deadline_ns={node.subscription.qos_profile.deadline.nanoseconds}', flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f'DONE received={node.received} missed={node.missed}', flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
