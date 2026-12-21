# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_launch/launch/robot.launch.py
# launch는 C++판에서도 Python. package 이름만 ch15_adv_launch_cpp로 교체.
"""최상위 launch: include + 조건 + 이벤트 핸들러로 구성을 흡수한다.

구성: minimal(use_sensor=false,use_planner=false) = {/core}
      full(true,true) = {/core, /sensors/sensor, /planner}
"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription,
                            LogInfo, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    share = get_package_share_directory("ch15_adv_launch_cpp")
    base = IncludeLaunchDescription(PythonLaunchDescriptionSource(
        os.path.join(share, "launch", "base.launch.py")))
    sensor = Node(package="ch15_adv_launch_cpp", executable="worker_node",
                  name="sensor", namespace="sensors", output="screen",
                  condition=IfCondition(LaunchConfiguration("use_sensor")))
    planner = Node(package="ch15_adv_launch_cpp", executable="worker_node",
                   name="planner", output="screen",
                   condition=IfCondition(LaunchConfiguration("use_planner")))
    on_sensor_exit = RegisterEventHandler(OnProcessExit(
        target_action=sensor,
        on_exit=[LogInfo(msg="EVENT sensor process exited")]))
    return LaunchDescription([
        DeclareLaunchArgument("use_sensor", default_value="true"),
        DeclareLaunchArgument("use_planner", default_value="true"),
        base, sensor, planner, on_sensor_exit,
    ])
