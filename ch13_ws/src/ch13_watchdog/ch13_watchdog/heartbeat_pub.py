"""주기적으로 heartbeat를 발행한다. --stop-after로 침묵을 재현할 수 있다.

노드를 죽이는 대신 발행만 멈추면, "노드는 살아 있는데 데이터가 없는"
상황을 deadline 감지가 어떻게 잡는지 분리해서 볼 수 있다.
"""
import argparse
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.utilities import remove_ros_args
from std_msgs.msg import String

from .rules import DEADLINE_S, HEARTBEAT_PERIOD_S


class HeartbeatPublisher(Node):
    def __init__(self, stop_after_s):
        super().__init__('heartbeat_pub', namespace='/ch13')
        qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            # 발행자가 약속하는 최대 갱신 간격. 구독자 요구보다 길면
            # 호환되지 않으므로 양쪽이 같은 값을 쓴다.
            deadline=Duration(nanoseconds=int(DEADLINE_S * 1e9)),
        )
        self.publisher = self.create_publisher(String, 'heartbeat', qos)
        self.seq = 0
        self.stop_after_s = stop_after_s
        self.started = time.monotonic()
        self.stopped = False
        self.timer = self.create_timer(HEARTBEAT_PERIOD_S, self.on_timer)

    def on_timer(self):
        if self.stopped:
            return
        if (self.stop_after_s > 0
                and time.monotonic() - self.started >= self.stop_after_s):
            self.stopped = True
            print(f'STOPPED seq={self.seq} (node still alive)', flush=True)
            return
        self.seq += 1
        msg = String(data=f'heartbeat seq={self.seq}')
        self.publisher.publish(msg)
        print(f'TX {msg.data}', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--stop-after', type=float, default=0.0,
                        help='이 초 뒤 발행을 멈춘다. 0이면 멈추지 않는다')
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = HeartbeatPublisher(args.stop_after)
    print(f'Ready /ch13/heartbeat period={HEARTBEAT_PERIOD_S}s '
          f'deadline={DEADLINE_S}s stop_after={args.stop_after}s', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
