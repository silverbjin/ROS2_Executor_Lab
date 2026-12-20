"""공통 조회 도구: lookup + 점 변환 결과를 한 줄로 출력한다.

--stamp-mode latest(최신) | now(노드 시계 현재 시점) | past(과거 시점)
bag 재생(LAB-A6)에서는 use_sim_time 파라미터가 now의 의미를 바꾼다.
실패하면 LOOKUP_FAILED를 출력한다(죽지 않는다).
"""
import argparse
import math
import time

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformException, TransformListener


def rotate_point(q, point):
    """쿼터니언 회전을 점에 적용한다 (v' = v + 2*cross(q_xyz, cross(q_xyz,v)+w*v))."""
    x, y, z, w = q.x, q.y, q.z, q.w
    px, py, pz = point
    cx = y * pz - z * py + w * px
    cy = z * px - x * pz + w * py
    cz = x * py - y * px + w * pz
    return (px + 2.0 * (y * cz - z * cy),
            py + 2.0 * (z * cx - x * cz),
            pz + 2.0 * (x * cy - y * cx))


def transform_point(transform, point):
    t = transform.transform.translation
    rx, ry, rz = rotate_point(transform.transform.rotation, point)
    return (t.x + rx, t.y + ry, t.z + rz)


def yaw_deg_of(transform):
    q = transform.transform.rotation
    yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                     1.0 - 2.0 * (q.y * q.y + q.z * q.z))
    return math.degrees(yaw)


class TfProbe(Node):
    def __init__(self):
        super().__init__("tf_probe")
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

    def spin_for(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            rclpy.spin_once(self, timeout_sec=0.05)

    def lookup(self, target, source, stamp, wait_s=0.5):
        return self.buffer.lookup_transform(
            target, source, stamp, timeout=Duration(seconds=wait_s))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="map")
    parser.add_argument("--source", default="lidar_link")
    parser.add_argument("--px", type=float, default=0.0)
    parser.add_argument("--py", type=float, default=0.0)
    parser.add_argument("--pz", type=float, default=0.0)
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--stamp-mode", choices=["latest", "now", "past"],
                        default="latest")
    parser.add_argument("--past-sec", type=float, default=0.4)
    parser.add_argument("--samples", type=int, default=1)
    parser.add_argument("--interval", type=float, default=0.25)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = TfProbe()
    point = (args.px, args.py, args.pz)
    try:
        if args.stamp_mode == "latest":
            deadline = time.monotonic() + args.timeout
            transform = None
            last_error = None
            while time.monotonic() < deadline:
                node.spin_for(0.1)
                try:
                    transform = node.lookup(args.target, args.source,
                                            rclpy.time.Time())
                    break
                except TransformException as exc:
                    last_error = exc
            if transform is None:
                print(f"LOOKUP_FAILED target={args.target} "
                      f"source={args.source} "
                      f"error={type(last_error).__name__}: {last_error}",
                      flush=True)
                return
            for i in range(args.samples):
                if i > 0:
                    node.spin_for(args.interval)
                    try:
                        transform = node.lookup(args.target, args.source,
                                                rclpy.time.Time())
                    except TransformException as exc:
                        print(f"SAMPLE {i} LOOKUP_FAILED "
                              f"error={type(exc).__name__}", flush=True)
                        continue
                x, y, z = transform_point(transform, point)
                print(f"SAMPLE {i} x={x:.3f} y={y:.3f} z={z:.3f}",
                      flush=True)
        else:
            # 버퍼가 채워질 시간을 준 뒤 노드 시계 기준 시점으로 조회한다.
            node.spin_for(min(args.timeout, 1.5))
            stamp = node.get_clock().now()
            if args.stamp_mode == "past":
                stamp = stamp - Duration(seconds=args.past_sec)
            # lookup 대기 중에는 콜백이 돌지 않아 버퍼가 갱신되지 않는다.
            # spin과 짧은 조회를 번갈아 하며 해당 시점 데이터가 도착하길
            # 기다린다 (bag 재생에서 /clock이 TF보다 앞서는 경우).
            transform = None
            last_error = None
            deadline = time.monotonic() + args.timeout
            while time.monotonic() < deadline:
                if args.stamp_mode == "now":
                    # 현재 시점 조회는 재시도마다 시점을 새로 찍는다.
                    # 고정하면 오프셋 주입(LAB-A5)에서도 데이터가 따라잡아
                    # 실패가 재현되지 않는다.
                    # 발행 주기(10 Hz) 안쪽 근사로 0.15 s를 뺀다.
                    # 오프셋 -0.4 s 주입에서는 여전히 미래 조회라 실패한다.
                    stamp = (node.get_clock().now()
                             - Duration(seconds=0.15))
                try:
                    transform = node.lookup(args.target, args.source, stamp,
                                            wait_s=0.2)
                    break
                except TransformException as exc:
                    last_error = exc
                    node.spin_for(0.1)
            if transform is None:
                exc = last_error
                print(f"LOOKUP_FAILED target={args.target} "
                      f"source={args.source} stamp_mode={args.stamp_mode} "
                      f"error={type(exc).__name__}: {exc}", flush=True)
                return
        x, y, z = transform_point(transform, point)
        print(f"RESULT target={args.target} source={args.source} "
              f"x={x:.3f} y={y:.3f} z={z:.3f} "
              f"yaw_deg={yaw_deg_of(transform):.2f}", flush=True)
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
