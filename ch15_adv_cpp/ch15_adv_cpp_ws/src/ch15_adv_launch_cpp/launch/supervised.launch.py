# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/launch/supervised.launch.py
# launch는 C++판에서도 Python. package 이름만 ch15_adv_launch_cpp로 교체.
"""프로세스 감독: 크래시 주입 노드를 respawn으로 자동 복구한다 (LAB-A4)."""
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_adv_launch_cpp", executable="worker_node",
             name="core", output="screen", respawn=True, respawn_delay=1.0,
             parameters=[{"crash_after_sec": 2.0}]),
    ])
