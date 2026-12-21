# CH16 본편 C++판 — demo.launch.py (D-01/D-02 기준 구성)
# Python 원본: docs/ch16/P04/R01/ch16_ws/src/ch16_basic/launch/demo.launch.py
# launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가
# Python 기반). 바뀌는 것은 package 이름뿐이다: ch16_basic -> ch16_basic_cpp.
# 실행 파일 이름(signal_publisher 등)은 Python판과 동일하게 유지했다.
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="ch16_basic_cpp", executable="signal_publisher",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic_cpp", executable="listener",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic_cpp", executable="marker_publisher",
             namespace="ch16", output="screen",
             parameters=[{"scale": 0.5, "alpha": 1.0, "frame_id": "map"}]),
        Node(package="tf2_ros", executable="static_transform_publisher",
             name="map_to_base_link", output="screen",
             arguments=["--x", "0", "--y", "0", "--z", "0",
                        "--roll", "0", "--pitch", "0", "--yaw", "0",
                        "--frame-id", "map", "--child-frame-id", "base_link"]),
        Node(package="tf2_ros", executable="static_transform_publisher",
             name="base_link_to_lidar_link", output="screen",
             arguments=["--x", "0.3", "--y", "0", "--z", "0.2",
                        "--roll", "0", "--pitch", "0", "--yaw", "0",
                        "--frame-id", "base_link",
                        "--child-frame-id", "lidar_link"]),
    ])
