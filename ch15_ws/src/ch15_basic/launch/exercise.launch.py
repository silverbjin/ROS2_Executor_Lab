"""TODO (student exercise): launch two talkers in namespaces robot1/robot2
and one listener remapped to /robot1/chatter, injecting config/params.yaml.
See the lab guide. This stub only prints guidance."""

def generate_launch_description():
    from launch import LaunchDescription
    from launch.actions import LogInfo
    return LaunchDescription([
        LogInfo(msg="TODO exercise.launch.py: complete the launch description"),
    ])
