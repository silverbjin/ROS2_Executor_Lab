"""D-07 (advanced) launch_testing integration test. TODO-5: extend the
assertions (e.g. marker fields, fault stop) after completing TODO-1/2.
Skipped automatically when launch_testing is unavailable."""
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
        proc_output.assertWaitFor("RECEIVED data=signal=", timeout=15)
