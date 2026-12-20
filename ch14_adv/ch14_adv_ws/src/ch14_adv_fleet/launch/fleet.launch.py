"""LAB-A4 launch. 인자: mode(separated|shared)"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("mode", default_value="separated"),
        Node(package="ch14_adv_fleet", executable="fleet_broadcaster",
             name="fleet_broadcaster",
             arguments=["--mode", LaunchConfiguration("mode")]),
    ])
