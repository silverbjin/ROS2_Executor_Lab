"""ROS 2 경보 노드 골격. 실제 관절 명령은 하지 않는다."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, Float64MultiArray


class MonitorNode(Node):
    def __init__(self) -> None:
        super().__init__("lv2_d07_monitor")
        self.create_subscription(Float64MultiArray, "/d07/cartesian_velocity", self._on_velocity, 10)
        self.joint_publisher = self.create_publisher(Float64MultiArray, "/d07/joint_velocity", 10)
        self.sigma_publisher = self.create_publisher(Float64, "/d07/sigma_min", 10)

    def _on_velocity(self, msg: Float64MultiArray) -> None:
        self.get_logger().info(f"cartesian_velocity={list(msg.data)}")


def main() -> None:
    rclpy.init()
    rclpy.spin(MonitorNode())
    rclpy.shutdown()
