# C++판에서도 launch 파일은 Python launch를 그대로 쓴다(ROS 2 표준).
# 노드 본체만 C++ 실행 파일로 교체됐고 인자 계약은 Python판과 같다.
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
