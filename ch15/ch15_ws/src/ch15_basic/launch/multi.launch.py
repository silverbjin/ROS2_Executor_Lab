from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_basic", executable="talker", name="talker",
             namespace="robot1", parameters=[{"message_prefix": "robot1"}], output="screen"),
        Node(package="ch15_basic", executable="talker", name="talker",
             namespace="robot2", parameters=[{"message_prefix": "robot2"}], output="screen"),
    ])
