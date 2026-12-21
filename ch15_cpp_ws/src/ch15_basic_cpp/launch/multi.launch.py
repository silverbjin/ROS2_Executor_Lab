# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/launch/multi.launch.py
# launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가 Python 기반).
# 달라지는 것은 package 이름(ch15_basic -> ch15_basic_cpp)뿐이며,
# executable 이름(talker/listener)은 Python판과 동일하게 유지했다.
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package="ch15_basic_cpp", executable="talker", name="talker",
             namespace="robot1", parameters=[{"message_prefix": "robot1"}], output="screen"),
        Node(package="ch15_basic_cpp", executable="talker", name="talker",
             namespace="robot2", parameters=[{"message_prefix": "robot2"}], output="screen"),
    ])
