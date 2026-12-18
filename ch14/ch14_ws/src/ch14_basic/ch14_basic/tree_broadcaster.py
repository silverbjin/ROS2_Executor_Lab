"""TF 트리를 방송한다: map -> odom -> base_link -> lidar/camera.

정적 변환(고정 장착)은 한 번만 발행해 /tf_static에 남기고,
동적 변환(로봇 움직임)은 매 주기 새로 발행한다. 이 구분이
"센서는 몸에 붙어 함께 움직인다"는 사실을 코드로 표현하는 방법이다.
합성 데이터만 사용하며 실제 로봇과 연결되지 않는다.
"""
import argparse
import math
import time

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from .rules import CAMERA_OFFSET, LIDAR_OFFSET

MOVING_SPEED_MPS = 0.5  # 이동 모드에서 base_link가 +x로 가는 속도


def make_transform(node, parent, child, x, y, z, yaw_rad):
    """TransformStamped 하나를 채운다. 세 가지가 핵심이다:
    부모/자식 프레임 이름, 타임스탬프, 변환값(병진+쿼터니언)."""
    t = TransformStamped()
    t.header.stamp = node.get_clock().now().to_msg()
    t.header.frame_id = parent
    t.child_frame_id = child
    t.transform.translation.x = float(x)
    t.transform.translation.y = float(y)
    t.transform.translation.z = float(z)
    # 회전은 쿼터니언으로 넣는다. 2D 회전(yaw)이면 z, w 두 성분으로 끝난다.
    t.transform.rotation.z = math.sin(yaw_rad / 2.0)
    t.transform.rotation.w = math.cos(yaw_rad / 2.0)
    return t


class TreeBroadcaster(Node):
    def __init__(self, mode, x, y, yaw_deg):
        super().__init__('tree_broadcaster')
        self.mode = mode
        self.fixed_pose = (x, y, math.radians(yaw_deg))
        self.started = time.monotonic()

        # 정적 변환: 한 번만 발행하면 /tf_static에 남아 늦게 뜬 노드도 받는다.
        self.static_br = StaticTransformBroadcaster(self)
        self.static_br.sendTransform([
            make_transform(self, 'map', 'odom', 0.0, 0.0, 0.0, 0.0),
            make_transform(self, 'base_link', 'lidar_link',
                           LIDAR_OFFSET[0], LIDAR_OFFSET[1], 0.2, 0.0),
            make_transform(self, 'base_link', 'camera_link',
                           CAMERA_OFFSET[0], CAMERA_OFFSET[1], 0.3, 0.0),
        ])

        # 동적 변환: 로봇이 움직이므로 매 주기 새로 발행한다.
        self.br = TransformBroadcaster(self)
        self.create_timer(0.1, self.on_timer)

    def on_timer(self):
        if self.mode == 'moving':
            x = MOVING_SPEED_MPS * (time.monotonic() - self.started)
            pose = (x, 0.0, 0.0)
        else:
            pose = self.fixed_pose
        self.br.sendTransform(
            make_transform(self, 'odom', 'base_link', pose[0], pose[1], 0.0, pose[2]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['fixed', 'moving'], default='fixed')
    parser.add_argument('--x', type=float, default=1.0)
    parser.add_argument('--y', type=float, default=2.0)
    parser.add_argument('--yaw-deg', type=float, default=90.0)
    args = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    node = TreeBroadcaster(args.mode, args.x, args.y, args.yaw_deg)
    print(f'Ready tree mode={args.mode} x={args.x} y={args.y} '
          f'yaw_deg={args.yaw_deg}', flush=True)
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print('DONE tree_broadcaster', flush=True)
        node.destroy_node()
        rclpy.try_shutdown()
