# C++판에서도 launch 파일은 Python launch를 그대로 쓴다(ROS 2 표준).
# launch는 노드를 띄우는 설정 스크립트라 언어 교체 대상이 아니며,
# 노드 본체(node_pub)만 C++ 실행 파일로 교체됐고 인자 계약은 같다.
# Python 원본 대응: ch13_adv_ws/src/ch13_adv_discovery/launch/domain_separation.launch.py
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
