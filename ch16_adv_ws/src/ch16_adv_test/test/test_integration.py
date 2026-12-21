"""LAB-A7 launch_testing 통합 테스트 (본편 D-07 HOLD 해소 과제).

실행 방식 주의: 이 파일은 `launch_test` 러너로 실행한다.
`python3 -m pytest`로 돌리면 proc_output 픽스처가 주입되지 않아
테스트가 발견·실행되지 않는다(본편 D-07 타임아웃의 원인 후보).
"""
import time
import unittest

import launch
import launch_ros.actions
import launch_testing.actions
import launch_testing.asserts


def generate_test_description():
    return launch.LaunchDescription([
        launch_ros.actions.Node(
            package="ch16_adv_observe", executable="signal_source",
            namespace="ch16_adv", output="screen"),
        launch_ros.actions.Node(
            package="ch16_adv_record", executable="bag_listener",
            namespace="ch16_adv", output="screen"),
        launch_testing.actions.ReadyToTest(),
    ])


class TestSignalFlow(unittest.TestCase):
    def test_listener_receives(self, proc_output):
        # assertWaitFor가 CI에서 출력을 놓치는 사례가 있어(수신 197건에도
        # 타임아웃) 대기 후 누적 출력 검사로 판정한다.
        time.sleep(5)
        launch_testing.asserts.assertInStdout(
            proc_output, "RECEIVED count=", process="bag_listener")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info, allowable_exit_codes=[0, -2, -15])
