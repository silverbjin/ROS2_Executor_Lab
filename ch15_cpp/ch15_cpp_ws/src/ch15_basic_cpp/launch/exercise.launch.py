# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/launch/exercise.launch.py
# launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가 Python 기반).
# 달라지는 것은 package 이름(ch15_basic -> ch15_basic_cpp)뿐이며,
# executable 이름(talker/listener)은 Python판과 동일하게 유지했다.
"""TODO (student exercise): launch two talkers in namespaces robot1/robot2
and one listener remapped to /robot1/chatter, injecting config/params.yaml.
See the lab guide. This stub only prints guidance."""

def generate_launch_description():
    from launch import LaunchDescription
    from launch.actions import LogInfo
    return LaunchDescription([
        LogInfo(msg="TODO exercise.launch.py: complete the launch description"),
    ])
