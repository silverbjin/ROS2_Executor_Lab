# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_perf/launch/perf_composed.launch.py
# 패키지 이름이 같아 내용 변경 없음. launch는 Python으로 쓴다.
"""합성: 한 컨테이너 프로세스 안 intra-process 통신 (제로 카피 조건)."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode
from launch_ros.parameter_descriptions import ParameterValue

def _params():
    return [{"size_bytes": ParameterValue(
                 LaunchConfiguration("size_bytes"), value_type=int),
             "count": ParameterValue(
                 LaunchConfiguration("count"), value_type=int),
             "rate_hz": ParameterValue(
                 LaunchConfiguration("rate_hz"), value_type=float)}]

def generate_launch_description():
    container = ComposableNodeContainer(
        name="perf_container", namespace="",
        package="rclcpp_components", executable="component_container",
        output="screen",
        composable_node_descriptions=[
            ComposableNode(package="ch15_adv_perf",
                           plugin="ch15_adv_perf::PerfPub",
                           name="perf_pub", parameters=_params(),
                           extra_arguments=[{"use_intra_process_comms": True}]),
            ComposableNode(package="ch15_adv_perf",
                           plugin="ch15_adv_perf::PerfSub",
                           name="perf_sub", parameters=_params(),
                           extra_arguments=[{"use_intra_process_comms": True}]),
        ])
    return LaunchDescription([
        DeclareLaunchArgument("size_bytes", default_value="200"),
        DeclareLaunchArgument("count", default_value="100"),
        DeclareLaunchArgument("rate_hz", default_value="50.0"),
        container,
    ])
