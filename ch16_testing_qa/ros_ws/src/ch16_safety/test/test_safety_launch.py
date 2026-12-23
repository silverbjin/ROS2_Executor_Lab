"""실제 ROS 2 토픽 왕복 검증. Gazebo 및 모터 연결 없이 실행."""
import os
import time
import unittest
import uuid

import launch
import launch_ros.actions
import launch_testing.actions
import rclpy
from std_msgs.msg import Float64


def generate_test_description():
    # 각 테스트를 다른 namespace에 격리한다.
    ns = "ch16_it_" + uuid.uuid4().hex[:12]
    bad_topic = os.environ.get("CH16_BAD_TOPIC", "0") == "1"
    safety_node = launch_ros.actions.Node(
        package="ch16_safety", executable="safety_node",
        namespace=ns, output="screen",
        remappings=[("stop_distance", "wrong_stop_distance")] if bad_topic else [],
    )
    return launch.LaunchDescription([
        safety_node, launch_testing.actions.ReadyToTest(),
    ]), {"namespace": ns}


class TestSafetyIntegration(unittest.TestCase):
    def test_stop_distance_topic(self, namespace):
        rclpy.init()
        node = rclpy.create_node("probe", namespace=namespace)
        received = []
        pub = node.create_publisher(Float64, "speed", 10)
        sub = node.create_subscription(
            Float64, "stop_distance", lambda msg: received.append(msg.data), 10)
        try:
            # ReadyToTest은 DDS endpoint 매칭 완료를 의미하지 않는다.
            deadline = time.monotonic() + 10.0
            while time.monotonic() < deadline:
                if pub.get_subscription_count() > 0 and sub.get_publisher_count() > 0:
                    break
                rclpy.spin_once(node, timeout_sec=0.1)
            self.assertGreater(pub.get_subscription_count(), 0, "INPUT_ENDPOINT_MISSING")
            self.assertGreater(sub.get_publisher_count(), 0, "OUTPUT_ENDPOINT_MISSING")

            # 서로 다른 입력을 순차 전송하여 고정 출력 구현도 검출한다.
            for speed, expected in [(2.0, 4.0 / 3.0), (1.0, 1.0 / 3.0)]:
                received.clear()
                pub.publish(Float64(data=speed))
                deadline = time.monotonic() + 5.0
                while not received and time.monotonic() < deadline:
                    rclpy.spin_once(node, timeout_sec=0.1)
                self.assertTrue(received, "OUTPUT_MESSAGE_MISSING")
                self.assertAlmostEqual(received[-1], expected, places=6)
        finally:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()
