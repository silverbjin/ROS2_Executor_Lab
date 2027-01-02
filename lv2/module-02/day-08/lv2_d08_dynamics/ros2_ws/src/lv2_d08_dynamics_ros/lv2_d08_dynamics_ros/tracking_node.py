"""ROS 2 추종 노드 골격. 실제 관절 명령은 하지 않는다."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Float64MultiArray


class TrackingNode(Node):
    def __init__(self) -> None:
        super().__init__("lv2_d08_tracking")
        self.create_subscription(Float64MultiArray, "/d08/joint_reference", self._on_reference, 10)
        self.state_publisher = self.create_publisher(Float64MultiArray, "/d08/joint_state", 10)
        self.error_publisher = self.create_publisher(Float64, "/d08/tracking_error", 10)

    def _on_reference(self, msg: Float64MultiArray) -> None:
        self.get_logger().info(f"joint_reference={list(msg.data)}")


def main() -> None:
    rclpy.init()
    rclpy.spin(TrackingNode())
    rclpy.shutdown()
