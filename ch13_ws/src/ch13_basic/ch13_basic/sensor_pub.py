"""합성 스캔 요약을 Best-Effort로 주기 발행한다.

센서 스트림은 최신값이 중요하므로 유실된 옛 값을 재전송하지 않는다.
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

from .rules import (PUBLISH_PERIOD_S, SENSOR_DEPTH, SENSOR_DURABILITY,
                    SENSOR_RELIABILITY, scan_summary)

RELIABILITY = {'best_effort': ReliabilityPolicy.BEST_EFFORT,
               'reliable': ReliabilityPolicy.RELIABLE}
DURABILITY = {'volatile': DurabilityPolicy.VOLATILE,
              'transient_local': DurabilityPolicy.TRANSIENT_LOCAL}


def sensor_qos():
    """rules.py의 문자열 설정을 rclpy QoSProfile로 바꾼다."""
    return QoSProfile(
        reliability=RELIABILITY[SENSOR_RELIABILITY],
        durability=DURABILITY[SENSOR_DURABILITY],
        history=HistoryPolicy.KEEP_LAST,
        depth=SENSOR_DEPTH,
    )


class SensorPublisher(Node):
    def __init__(self):
        super().__init__('sensor_pub', namespace='/ch13')
        self.publisher = self.create_publisher(
            String, 'scan_summary', sensor_qos())
        self.seq = 0
        self.timer = self.create_timer(PUBLISH_PERIOD_S, self.on_timer)

    def on_timer(self):
        self.seq += 1
        msg = String(data=scan_summary(self.seq))
        self.publisher.publish(msg)
        # 발행 횟수를 따로 찍어야 구독자 수신 횟수와 비교할 수 있다.
        print(f'TX {msg.data}', flush=True)


def main():
    rclpy.init()
    node = SensorPublisher()
    print(f'Ready /ch13/scan_summary reliability={SENSOR_RELIABILITY} '
          f'durability={SENSOR_DURABILITY} depth={SENSOR_DEPTH}', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
