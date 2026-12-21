# C++판에서도 launch 파일은 Python launch를 그대로 쓴다(ROS 2 표준).
# 노드 본체만 C++ 실행 파일로 교체됐고 인자 계약은 Python판과 같다.
"""LAB-A2: URDF -> robot_state_publisher TF 트리 재현.

map -> odom -> base_link 정적 체인 위에 URDF 트리
(base_link -> lidar/camera/pan -> tilt -> ptz_camera)를 얹는다.
인자: pan_deg, tilt_deg, base_x, base_y, base_yaw_rad
"""
import pathlib

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    urdf_path = pathlib.Path(
        get_package_share_directory("ch14_adv_robot")) / "urdf" / "adv_robot.urdf"
    robot_description = urdf_path.read_text()
    return LaunchDescription([
        DeclareLaunchArgument("pan_deg", default_value="30.0"),
        DeclareLaunchArgument("tilt_deg", default_value="0.0"),
        DeclareLaunchArgument("base_x", default_value="1.0"),
        DeclareLaunchArgument("base_y", default_value="2.0"),
        DeclareLaunchArgument("base_yaw_rad", default_value="1.5707963267948966"),
        Node(package="tf2_ros", executable="static_transform_publisher",
             name="map_odom_static",
             arguments=["--x", "0", "--y", "0", "--z", "0",
                        "--yaw", "0", "--pitch", "0", "--roll", "0",
                        "--frame-id", "map", "--child-frame-id", "odom"]),
        Node(package="tf2_ros", executable="static_transform_publisher",
             name="odom_base_static",
             arguments=["--x", LaunchConfiguration("base_x"),
                        "--y", LaunchConfiguration("base_y"),
                        "--z", "0",
                        "--yaw", LaunchConfiguration("base_yaw_rad"),
                        "--pitch", "0", "--roll", "0",
                        "--frame-id", "odom", "--child-frame-id", "base_link"]),
        Node(package="robot_state_publisher",
             executable="robot_state_publisher",
             name="robot_state_publisher",
             parameters=[{"robot_description": robot_description}]),
        Node(package="ch14_adv_robot", executable="joint_state_pub",
             name="joint_state_pub",
             arguments=["--pan-deg", LaunchConfiguration("pan_deg"),
                        "--tilt-deg", LaunchConfiguration("tilt_deg")]),
    ])
