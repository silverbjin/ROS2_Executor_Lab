"""프로세스 감독: 크래시 주입 노드를 respawn으로 자동 복구한다 (LAB-A4)."""
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_adv_launch", executable="worker_node",
             name="core", output="screen", respawn=True, respawn_delay=1.0,
             parameters=[{"crash_after_sec": 2.0}]),
    ])
