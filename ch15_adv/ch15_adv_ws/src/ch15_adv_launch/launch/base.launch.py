"""하위 launch: 항상 뜨는 core 노드 (계층화의 바닥)."""
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_adv_launch", executable="worker_node",
             name="core", output="screen",
             parameters=[{"gain": 1.5}]),
    ])
