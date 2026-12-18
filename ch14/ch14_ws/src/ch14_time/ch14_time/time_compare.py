"""측정 시점 변환과 현재 시점 변환의 차이를 잰다.

카메라가 0.1초 전에 찍은 영상에서 장애물을 검출했다면, 그 장애물은
"영상을 찍은 그 시점"의 변환으로 옮겨야 한다. 지금 변환을 쓰면
그사이 로봇이 움직인 만큼 오차가 생긴다. 이 노드는 그 오차를
숫자로 보여준다. 이동 모드 tree_broadcaster와 함께 실행한다.
"""
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from tf2_ros import Buffer, TransformException, TransformListener

from .rules import WAIT_S


class TimeCompare(Node):
    def __init__(self):
        super().__init__('time_compare')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

    def lookup_x(self, stamp):
        """map 기준 lidar_link 원점의 x 좌표를 주어진 시점으로 조회한다."""
        transform = self.buffer.lookup_transform(
            'map', 'lidar_link', stamp, timeout=Duration(seconds=2.0))
        return transform.transform.translation.x

    def spin_for(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)


def main():
    rclpy.init()
    node = TimeCompare()
    try:
        # 발견이 끝나 변환이 실제로 버퍼에 들어온 뒤에야 기준 시각을 찍는다.
        # 먼저 찍으면 버퍼 최초 데이터보다 과거를 조회해 외삽 예외가 난다.
        deadline = time.monotonic() + 15.0
        while True:
            try:
                node.lookup_x(rclpy.time.Time())
                break
            except TransformException:
                if time.monotonic() > deadline:
                    raise
                node.spin_for(0.2)
        node.spin_for(0.5)
        stamp_past = node.get_clock().now()
        node.spin_for(WAIT_S)
        try:
            past_x = node.lookup_x(stamp_past)
            now_x = node.lookup_x(rclpy.time.Time())
        except TransformException as exc:
            print(f'LOOKUP_FAILED error={type(exc).__name__}: {exc}', flush=True)
            return
        print(f'PAST x={past_x:.2f}', flush=True)
        print(f'NOW x={now_x:.2f}', flush=True)
        print(f'DIFF={now_x - past_x:.2f}', flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
