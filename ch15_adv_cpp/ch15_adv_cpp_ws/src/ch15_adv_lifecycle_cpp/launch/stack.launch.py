# Python 원본: docs/ch15/ADV/R01/ch15_adv_ws/src/ch15_adv_lifecycle/launch/stack.launch.py
# launch는 C++판에서도 Python. package 이름만 ch15_adv_lifecycle_cpp로 교체.
"""lifecycle 노드 묶음 기동 (매니저는 별도 실행). fail_node로 실패 주입."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node

def generate_launch_description():
    fail = LaunchConfiguration("fail_node")
    actions = [DeclareLaunchArgument("fail_node", default_value="none")]
    for name in ["sensor", "perception", "planner", "controller"]:
        actions.append(Node(
            package="ch15_adv_lifecycle_cpp", executable="managed_node",
            name=name, output="screen",
            parameters=[{"fail_configure": PythonExpression(
                ["'", fail, "' == '", name, "'"])}]))
    return LaunchDescription(actions)
