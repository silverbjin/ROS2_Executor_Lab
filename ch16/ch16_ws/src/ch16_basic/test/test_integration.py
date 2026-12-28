"""D-07 (advanced) launch_testing integration test. TODO-5: extend the
assertions (e.g. marker fields, fault stop) after completing TODO-1/2.
Skipped automatically when launch_testing is unavailable."""
# 힌트(TODO-5): 기존 통합 테스트가 무엇을 보장하고 무엇을 보장하지 못하는지 나눠 보라. 노드 묶음의 계약을 관찰 가능한 출력으로 확인하는 assertion부터 확장하고, 시간 대기에만 기대는 검사는 플레이키해지기 쉬우니 주의하라.
# 관련 슬라이드: 본편 S-10 「테스트 피라미드 — 생기기 전에 잡는 쪽으로」, S-35 「한계와 심화 예고 — launch_testing과 Gazebo」
import unittest

import pytest

launch_testing = pytest.importorskip("launch_testing")
from launch import LaunchDescription  # noqa: E402
from launch_ros.actions import Node  # noqa: E402
import launch_testing.actions  # noqa: E402


@pytest.mark.launch_test
def generate_test_description():
    return LaunchDescription([
        Node(package="ch16_basic", executable="signal_publisher",
             namespace="ch16", output="screen"),
        Node(package="ch16_basic", executable="listener",
             namespace="ch16", output="screen"),
        launch_testing.actions.ReadyToTest(),
    ])


class TestSignalFlow(unittest.TestCase):
    def test_listener_receives(self, proc_output):
        proc_output.assertWaitFor("RECEIVED", timeout=30)
