"""Launch the LV2-D01 ROS 2 response experiment."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    arguments = [
        DeclareLaunchArgument("mode", default_value="closed"),
        DeclareLaunchArgument("plant_order", default_value="2"),
        DeclareLaunchArgument("gain_k", default_value="1.4"),
        DeclareLaunchArgument("tau", default_value="0.8"),
        DeclareLaunchArgument("omega_n", default_value="1.8"),
        DeclareLaunchArgument("zeta", default_value="0.45"),
        DeclareLaunchArgument("kp", default_value="2.0"),
        DeclareLaunchArgument("delay_sec", default_value="0.0"),
        DeclareLaunchArgument("disturbance_amplitude", default_value="0.0"),
        DeclareLaunchArgument("disturbance_time", default_value="4.0"),
        DeclareLaunchArgument("sample_period_sec", default_value="0.01"),
        DeclareLaunchArgument("output_limit", default_value="5.0"),
        DeclareLaunchArgument("output_csv", default_value="d01_log.csv"),
        DeclareLaunchArgument("duration_sec", default_value="10.0"),
    ]
    common = {"sample_period_sec": LaunchConfiguration("sample_period_sec")}
    nodes = [
        Node(package="lv2_d01_response_ros", executable="reference_generator", parameters=[common]),
        Node(
            package="lv2_d01_response_ros",
            executable="plant_simulator",
            parameters=[{
                **common,
                "plant_order": LaunchConfiguration("plant_order"),
                "gain_k": LaunchConfiguration("gain_k"),
                "tau": LaunchConfiguration("tau"),
                "omega_n": LaunchConfiguration("omega_n"),
                "zeta": LaunchConfiguration("zeta"),
                "output_limit": LaunchConfiguration("output_limit"),
            }],
        ),
        Node(
            package="lv2_d01_response_ros",
            executable="p_controller",
            parameters=[{
                **common,
                "mode": LaunchConfiguration("mode"),
                "kp": LaunchConfiguration("kp"),
                "delay_sec": LaunchConfiguration("delay_sec"),
                "output_limit": LaunchConfiguration("output_limit"),
            }],
        ),
        Node(
            package="lv2_d01_response_ros",
            executable="disturbance_injector",
            parameters=[{
                **common,
                "disturbance_amplitude": LaunchConfiguration("disturbance_amplitude"),
                "disturbance_time": LaunchConfiguration("disturbance_time"),
            }],
        ),
        Node(
            package="lv2_d01_response_ros",
            executable="metrics_logger",
            parameters=[{
                **common,
                "output_csv": LaunchConfiguration("output_csv"),
                "duration_sec": LaunchConfiguration("duration_sec"),
            }],
        ),
    ]
    return LaunchDescription(arguments + nodes)
