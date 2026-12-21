"""D-01/D-02 baseline: signal flow, marker, static TF (map->base_link->lidar_link)."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="ch16_basic", executable="signal_publisher",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic", executable="listener",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic", executable="marker_publisher",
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
