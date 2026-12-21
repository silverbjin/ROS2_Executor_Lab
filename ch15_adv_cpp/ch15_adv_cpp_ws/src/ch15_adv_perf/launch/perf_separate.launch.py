# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_perf/launch/perf_separate.launch.py
# 패키지 이름이 같아 내용 변경 없음. launch는 Python으로 쓴다.
"""분리 프로세스: 발행·구독이 별도 프로세스 (DDS 경유)."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def _params():
    return [{"size_bytes": ParameterValue(
                 LaunchConfiguration("size_bytes"), value_type=int),
             "count": ParameterValue(
                 LaunchConfiguration("count"), value_type=int),
             "rate_hz": ParameterValue(
                 LaunchConfiguration("rate_hz"), value_type=float)}]

def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("size_bytes", default_value="200"),
        DeclareLaunchArgument("count", default_value="100"),
        DeclareLaunchArgument("rate_hz", default_value="50.0"),
        Node(package="ch15_adv_perf", executable="perf_pub_node",
             name="perf_pub", output="screen", parameters=_params()),
        Node(package="ch15_adv_perf", executable="perf_sub_node",
             name="perf_sub", output="screen", parameters=_params()),
    ])
