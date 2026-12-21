# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/launch/demo.launch.py
# launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가 Python 기반).
# 달라지는 것은 package 이름(ch15_basic -> ch15_basic_cpp)뿐이며,
# executable 이름(talker/listener)은 Python판과 동일하게 유지했다.
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution

def generate_launch_description():
    params = PathJoinSubstitution([FindPackageShare("ch15_basic_cpp"), "config", "params.yaml"])
    return LaunchDescription([
        Node(package="ch15_basic_cpp", executable="talker", name="talker",
             parameters=[params], output="screen"),
        Node(package="ch15_basic_cpp", executable="listener", name="listener",
             output="screen"),
    ])
