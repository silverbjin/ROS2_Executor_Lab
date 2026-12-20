"""LAB-A8: 재시도·폴백·로깅 패턴을 적용한 lookup 노드 (참조 구현).

일시 끊김(방송 노드 늦은 시작)에서는 지수 백오프로 재시도해 살아남고,
끝내 실패하면 폴백 프레임으로 조회하며 FALLBACK_USED를 남긴다.
학생 TODO는 student_exercise.py에서 이 패턴을 변형·확장한다.
"""
import argparse
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformException, TransformListener

from .rules import backoff_delays
from .tf_probe import transform_point


class ResilientLookup(Node):
    def __init__(self):
        super().__init__("resilient_lookup")
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

    def spin_for(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)

    def try_lookup(self, target, source):
        self.spin_for(0.2)
        return self.buffer.lookup_transform(
            target, source, rclpy.time.Time(),
            timeout=Duration(seconds=0.5))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="map")
    parser.add_argument("--source", default="lidar_link")
    parser.add_argument("--fallback-source", default="")
    parser.add_argument("--px", type=float, default=0.0)
    parser.add_argument("--py", type=float, default=0.0)
    parser.add_argument("--max-attempts", type=int, default=8)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = ResilientLookup()
    point = (args.px, args.py, 0.0)
    try:
        delays = backoff_delays(args.max_attempts)
        for attempt in range(1, args.max_attempts + 1):
            try:
                transform = node.try_lookup(args.target, args.source)
            except TransformException as exc:
                print(f"RETRY attempt={attempt} source={args.source} "
                      f"error={type(exc).__name__}", flush=True)
                if attempt <= len(delays):
                    node.spin_for(delays[attempt - 1])
                continue
            x, y, z = transform_point(transform, point)
            print(f"RESULT target={args.target} source={args.source} "
                  f"x={x:.3f} y={y:.3f} z={z:.3f} attempts={attempt}",
                  flush=True)
            return
        if args.fallback_source:
            try:
                transform = node.try_lookup(args.target, args.fallback_source)
                x, y, z = transform_point(transform, point)
                print(f"FALLBACK_USED source={args.fallback_source} "
                      f"original={args.source}", flush=True)
                print(f"RESULT target={args.target} "
                      f"source={args.fallback_source} x={x:.3f} y={y:.3f} "
                      f"z={z:.3f} attempts={args.max_attempts}", flush=True)
                return
            except TransformException as exc:
                print(f"FALLBACK_FAILED source={args.fallback_source} "
                      f"error={type(exc).__name__}", flush=True)
        print(f"LOOKUP_FAILED target={args.target} source={args.source} "
              f"attempts={args.max_attempts}", flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
