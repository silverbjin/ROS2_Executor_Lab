"""LAB-A3 launch. 인자: yaw_error_rad, correction_rad, x_error_m"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("yaw_error_rad", default_value="0.03"),
        DeclareLaunchArgument("correction_rad", default_value="0.0"),
        DeclareLaunchArgument("x_error_m", default_value="0.0"),
        Node(package="ch14_adv_calib", executable="extrinsic_broadcaster",
             name="extrinsic_broadcaster",
             arguments=["--yaw-error-rad", LaunchConfiguration("yaw_error_rad"),
                        "--correction-rad", LaunchConfiguration("correction_rad"),
                        "--x-error-m", LaunchConfiguration("x_error_m")]),
    ])
