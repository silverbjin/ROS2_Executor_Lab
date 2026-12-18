from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution

def generate_launch_description():
    params = PathJoinSubstitution([FindPackageShare("ch15_basic"), "config", "params.yaml"])
    return LaunchDescription([
        Node(package="ch15_basic", executable="talker", name="talker",
             parameters=[params], output="screen"),
        Node(package="ch15_basic", executable="listener", name="listener",
             output="screen"),
    ])
