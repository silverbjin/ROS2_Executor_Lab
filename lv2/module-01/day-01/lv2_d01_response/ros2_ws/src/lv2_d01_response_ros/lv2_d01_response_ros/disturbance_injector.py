"""Step disturbance injector for LV2-D01."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class DisturbanceInjector(Node):
    def __init__(self) -> None:
        super().__init__("disturbance_injector")
        self.declare_parameter("disturbance_amplitude", 0.0)
        self.declare_parameter("disturbance_time", 4.0)
        self.declare_parameter("sample_period_sec", 0.01)
        self.elapsed = 0.0
        self.publisher = self.create_publisher(Float64, "/d01/disturbance", 10)
        self.create_timer(float(self.get_parameter("sample_period_sec").value), self._tick)

    def _tick(self) -> None:
        self.elapsed += float(self.get_parameter("sample_period_sec").value)
        message = Float64()
        message.data = float(self.get_parameter("disturbance_amplitude").value) if self.elapsed >= float(self.get_parameter("disturbance_time").value) else 0.0
        self.publisher.publish(message)


def main() -> None:
    rclpy.init()
    node = DisturbanceInjector()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
