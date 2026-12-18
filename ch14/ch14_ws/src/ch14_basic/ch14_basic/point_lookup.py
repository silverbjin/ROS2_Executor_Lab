"""한 프레임의 점을 다른 프레임으로 옮긴다: lookup + 점 변환.

우리는 프레임 이름 두 개만 주면 된다. 중간 변환을 찾아 연쇄하는
계산은 TF2가 트리 구조를 이용해 처리한다. 실패하면 예외를 그대로
죽지 않고 LOOKUP_FAILED로 출력해, 학생이 원인을 진단하게 한다.
"""
import argparse
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformException, TransformListener

from .rules import apply_transform


def transform_point(transform, px, py):
    """TransformStamped의 병진·회전으로 2D 점을 옮긴다.

    쿼터니언에서 yaw만 꺼내 rules.apply_transform과 같은 수식을 쓴다.
    손계산(rules)과 TF2 결과가 같은지 대조하는 것이 이 실습의 검증이다.
    """
    q = transform.transform.rotation
    yaw = 2.0 * __import__('math').atan2(q.z, q.w)
    t = transform.transform.translation
    return apply_transform((t.x, t.y, yaw), (px, py))


class PointLookup(Node):
    def __init__(self):
        super().__init__('point_lookup')
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', default='map')
    parser.add_argument('--source', default='lidar_link')
    parser.add_argument('--px', type=float, default=2.3)
    parser.add_argument('--py', type=float, default=0.0)
    parser.add_argument('--timeout', type=float, default=5.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = PointLookup()
    try:
        # 발견(discovery)이 끝나 변환이 버퍼에 들어올 시간을 준다.
        deadline = time.monotonic() + args.timeout
        transform = None
        last_error = None
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            try:
                transform = node.buffer.lookup_transform(
                    args.target, args.source, rclpy.time.Time(),
                    timeout=Duration(seconds=0.5))
                break
            except TransformException as exc:
                last_error = exc
        if transform is None:
            print(f'LOOKUP_FAILED target={args.target} source={args.source} '
                  f'error={type(last_error).__name__}: {last_error}', flush=True)
            return
        x, y = transform_point(transform, args.px, args.py)
        print(f'RESULT target={args.target} source={args.source} '
              f'x={x:.2f} y={y:.2f}', flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
