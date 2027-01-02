"""Step reference generator for LV2-D01."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class ReferenceGenerator(Node):
    def __init__(self) -> None:
        super().__init__("reference_generator")
        self.declare_parameter("amplitude", 1.0)
        self.declare_parameter("start_time_sec", 0.5)
        self.declare_parameter("sample_period_sec", 0.01)
        self.elapsed = 0.0
        self.publisher = self.create_publisher(Float64, "/d01/reference", 10)
        self.create_timer(float(self.get_parameter("sample_period_sec").value), self._tick)

    def _tick(self) -> None:
        period = float(self.get_parameter("sample_period_sec").value)
        self.elapsed += period
        message = Float64()
        message.data = float(self.get_parameter("amplitude").value) if self.elapsed >= float(self.get_parameter("start_time_sec").value) else 0.0
        self.publisher.publish(message)


def main() -> None:
    rclpy.init()
    node = ReferenceGenerator()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
