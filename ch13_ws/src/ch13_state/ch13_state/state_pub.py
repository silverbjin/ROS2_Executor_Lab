"""지도 상태를 Transient Local로 한 건 발행한 뒤 노드를 유지한다.

발행자가 살아 있어야 보관 중인 메시지를 늦게 온 구독자에게 건넬 수 있다.
그래서 발행 후 종료하지 않고 계속 실행 상태를 유지한다.
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

from .rules import MAP_STATE_TEXT, STATE_DEPTH, STATE_DURABILITY, STATE_RELIABILITY

RELIABILITY = {'best_effort': ReliabilityPolicy.BEST_EFFORT,
               'reliable': ReliabilityPolicy.RELIABLE}
DURABILITY = {'volatile': DurabilityPolicy.VOLATILE,
              'transient_local': DurabilityPolicy.TRANSIENT_LOCAL}


class StatePublisher(Node):
    def __init__(self):
        super().__init__('state_pub', namespace='/ch13')
        qos = QoSProfile(
            reliability=RELIABILITY[STATE_RELIABILITY],
            durability=DURABILITY[STATE_DURABILITY],
            history=HistoryPolicy.KEEP_LAST,
            depth=STATE_DEPTH,
        )
        self.publisher = self.create_publisher(String, 'map_state', qos)
        self.published = False
        # 디스커버리가 끝나기 전에 발행해도 Transient Local이 보관해 준다.
        self.timer = self.create_timer(0.5, self.publish_once)

    def publish_once(self):
        if self.published:
            return
        self.published = True
        self.publisher.publish(String(data=MAP_STATE_TEXT))
        print(f'TX {MAP_STATE_TEXT}', flush=True)
        print('Holding state for late subscribers. Ctrl+C to stop.', flush=True)


def main():
    rclpy.init()
    node = StatePublisher()
    print(f'Ready /ch13/map_state durability={STATE_DURABILITY} '
          f'depth={STATE_DEPTH}', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
