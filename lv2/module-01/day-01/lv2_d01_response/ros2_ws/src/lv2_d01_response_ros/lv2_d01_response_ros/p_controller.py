"""ROS 2 proportional controller node for LV2-D01."""

from __future__ import annotations

import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


def compute_control(
    reference: float,
    output: float,
    *,
    kp: float,
    delay_buffer: list[float],
    delay_steps: int,
    output_limit: float,
) -> tuple[float, float]:
    """Return tracking error and delayed, limited proportional control."""
    if delay_steps < 0:
        raise ValueError("delay_steps must be non-negative")
    # 관련 슬라이드: S39
    # 힌트: 오차를 만든 뒤 비례 이득, 지연 버퍼, 출력 제한 순서로 처리한다.
    raise NotImplementedError("TODO 5: compute_control")


class PController(Node):
    """Publish error and proportional control from reference and output."""

    def __init__(self) -> None:
        super().__init__("p_controller")
        self.declare_parameter("mode", "closed")
        self.declare_parameter("kp", 2.0)
        self.declare_parameter("delay_sec", 0.0)
        self.declare_parameter("sample_period_sec", 0.01)
        self.declare_parameter("output_limit", 5.0)
        self.reference = 0.0
        self.output = 0.0
        self.delay_buffer: list[float] = []
        self.create_subscription(Float64, "/d01/reference", self._on_reference, 10)
        self.create_subscription(Float64, "/d01/output", self._on_output, 10)
        self.control_publisher = self.create_publisher(Float64, "/d01/control", 10)
        self.error_publisher = self.create_publisher(Float64, "/d01/error", 10)
        period = float(self.get_parameter("sample_period_sec").value)
        self.create_timer(period, self._tick)

    def _on_reference(self, message: Float64) -> None:
        self.reference = float(message.data)

    def _on_output(self, message: Float64) -> None:
        self.output = float(message.data)

    def _tick(self) -> None:
        period = float(self.get_parameter("sample_period_sec").value)
        delay_steps = int(round(float(self.get_parameter("delay_sec").value) / period))
        if str(self.get_parameter("mode").value) == "open":
            error = self.reference - self.output
            control = float(np.clip(self.reference, -5.0, 5.0))
        else:
            error, control = compute_control(
                self.reference,
                self.output,
                kp=float(self.get_parameter("kp").value),
                delay_buffer=self.delay_buffer,
                delay_steps=delay_steps,
                output_limit=float(self.get_parameter("output_limit").value),
            )
        error_message = Float64()
        error_message.data = float(error)
        self.error_publisher.publish(error_message)
        control_message = Float64()
        control_message.data = float(control)
        self.control_publisher.publish(control_message)


def main() -> None:
    rclpy.init()
    node = PController()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
