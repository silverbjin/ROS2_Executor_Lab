# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/launch/base.launch.py
# launch는 C++판에서도 Python. package 이름만 ch15_adv_launch_cpp로 교체.
"""하위 launch: 항상 뜨는 core 노드 (계층화의 바닥)."""
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_adv_launch_cpp", executable="worker_node",
             name="core", output="screen",
             parameters=[{"gain": 1.5}]),
    ])
