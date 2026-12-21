"""LAB-A7 launch_testing 통합 테스트 (C++판 실행 파일 대상).

Python 원본: docs/ch16/ADV/R01/ch16_adv_ws/src/ch16_adv_test/test/test_integration.py
launch_testing 자체는 Python 도구라 테스트 파일은 Python으로 유지하고,
실행 대상만 C++ 패키지(ch16_adv_observe_cpp, ch16_adv_record_cpp)로 바꾼다.
실행은 `launch_test` 러너로 한다(pytest 아님, 본편 D-07 원인 참조).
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
            package="ch16_adv_observe_cpp", executable="signal_source",
            namespace="ch16_adv", output="screen"),
        launch_ros.actions.Node(
            package="ch16_adv_record_cpp", executable="bag_listener",
            namespace="ch16_adv", output="screen"),
        launch_testing.actions.ReadyToTest(),
    ])


class TestSignalFlow(unittest.TestCase):
    def test_listener_receives(self, proc_output):
        time.sleep(5)
        launch_testing.asserts.assertInStdout(
            proc_output, "RECEIVED count=", process="bag_listener")


@launch_testing.post_shutdown_test()
class TestShutdown(unittest.TestCase):
    def test_exit_codes(self, proc_info):
        launch_testing.asserts.assertExitCodes(proc_info, allowable_exit_codes=[0, -2, -15])
