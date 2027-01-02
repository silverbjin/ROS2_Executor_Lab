"""ROS 2 IK 노드 골격. 실제 관절 명령은 하지 않는다."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Float64MultiArray


class IkNode(Node):
    def __init__(self) -> None:
        super().__init__("lv2_d06_ik")
        self.create_subscription(Float64MultiArray, "/d06/target_xy", self._on_target, 10)
        self.joint_publisher = self.create_publisher(Float64MultiArray, "/d06/joint_angles", 10)
        self.error_publisher = self.create_publisher(Float64, "/d06/ik_error", 10)

    def _on_target(self, msg: Float64MultiArray) -> None:
        self.get_logger().info(f"target={list(msg.data)}")


def main() -> None:
    rclpy.init()
    rclpy.spin(IkNode())
    rclpy.shutdown()
