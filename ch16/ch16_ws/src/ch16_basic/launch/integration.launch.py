"""D-07 launch used by the launch_testing integration test."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="ch16_basic", executable="signal_publisher",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic", executable="listener",
             namespace="ch16", output="screen"),
    ])
