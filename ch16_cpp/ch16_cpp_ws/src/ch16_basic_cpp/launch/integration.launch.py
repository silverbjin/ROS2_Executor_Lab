# CH16 본편 C++판 — integration.launch.py (D-07 launch_testing용)
# Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/launch/integration.launch.py
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="ch16_basic_cpp", executable="signal_publisher",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic_cpp", executable="listener",
             namespace="ch16", output="screen"),
    ])
