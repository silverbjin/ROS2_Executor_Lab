"""ROS 2 브리지 노드 골격. 목표값 제한은 core.controller.clamp_goal을 사용한다."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class BridgeNode(Node):
    def __init__(self) -> None:
        super().__init__("lv2_d04_bridge")
        self.declare_parameter("goal_limit", 30.0)
        self.create_subscription(Float64, "/d04/goal_velocity", self._on_goal, 10)
        self.publisher = self.create_publisher(Float64, "/d04/present_velocity", 10)

    def _on_goal(self, msg: Float64) -> None:
        limit = float(self.get_parameter("goal_limit").value)
        goal = max(-limit, min(limit, msg.data))
        self.get_logger().info(f"goal_velocity={goal}")


def main() -> None:
    rclpy.init()
    rclpy.spin(BridgeNode())
    rclpy.shutdown()
