# Python 원본: docs/ch15/P04/R01/ch15_ws/src/ch15_basic/launch/exercise.launch.py
# launch 파일은 C++판에서도 Python으로 쓴다(launch 시스템 자체가 Python 기반).
# 달라지는 것은 package 이름(ch15_basic -> ch15_basic_cpp)뿐이며,
# executable 이름(talker/listener)은 Python판과 동일하게 유지했다.
"""TODO (student exercise): launch two talkers in namespaces robot1/robot2
and one listener remapped to /robot1/chatter, injecting config/params.yaml.
See the lab guide. This stub only prints guidance."""
# 힌트: 같은 talker를 네임스페이스로 갈라 두 대로 띄우는 구조부터 잡고,
#       listener는 remap으로 한쪽 토픽에만 연결한다. 파라미터는
#       config/params.yaml을 주입하는 위치를 launch 선언 안에서 찾는다.
#       완성 코드는 적지 말고, 토픽 목록이 어떻게 갈라질지 먼저 예측하라.
# 관련 슬라이드: S-15(launch 파일은 기동 구성을 선언한다),
#       S-16(같은 노드를 두 대 켜려면 이름부터 갈라야 한다),
#       S-17(파라미터를 YAML로 빼면 재빌드가 사라진다).

def generate_launch_description():
    from launch import LaunchDescription
    from launch.actions import LogInfo
    return LaunchDescription([
        LogInfo(msg="TODO exercise.launch.py: complete the launch description"),
    ])
