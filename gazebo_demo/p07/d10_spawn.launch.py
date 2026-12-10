"""Isolated D10 model override; reuse installed TurtleBot3 bridge configuration."""
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from pathlib import Path

def generate_launch_description():
    share=Path(get_package_share_directory("turtlebot3_gazebo"))
    model=LaunchConfiguration("model_path")
    return LaunchDescription([
        DeclareLaunchArgument("model_path"),
        Node(package="ros_gz_sim",executable="create",arguments=["-name","waffle_pi","-file",model,"-x","0.0","-y","0.0","-z","0.01"],output="screen"),
        Node(package="ros_gz_bridge",executable="parameter_bridge",arguments=["--ros-args","-p",f"config_file:={share/'params/turtlebot3_waffle_pi_bridge.yaml'}"],output="screen"),
        Node(package="ros_gz_image",executable="image_bridge",arguments=["/camera/image_raw"],output="screen"),
    ])
