"""다중 로봇 네임스페이스 분리 실행 예시 (LAB-A5).

도메인 분리는 환경변수(ROS_DOMAIN_ID) 수준이라 launch 안에서 바꾸지
않는다. 여기서는 같은 도메인에서 네임스페이스로 이름을 분리한다.
"""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="ch13_adv_discovery", executable="node_pub",
             namespace="robot1", arguments=["--count", "1000"],
             output="screen"),
        Node(package="ch13_adv_discovery", executable="node_pub",
             namespace="robot2", arguments=["--count", "1000"],
             output="screen"),
    ])
