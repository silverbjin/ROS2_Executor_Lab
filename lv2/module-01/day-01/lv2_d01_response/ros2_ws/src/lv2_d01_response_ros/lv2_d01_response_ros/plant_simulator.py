"""ROS 2 plant simulator node for LV2-D01."""

from __future__ import annotations

import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


def step_plant(
    state,
    total_input: float,
    *,
    plant_order: int,
    gain_k: float,
    tau: float,
    omega_n: float,
    zeta: float,
    sample_period_sec: float,
    output_limit: float,
) -> np.ndarray:
    """Advance the selected plant by one Euler step."""
    # 관련 슬라이드: S37
    # 힌트: 현재 상태와 입력으로 미분을 구한 뒤 샘플 주기만큼 전진한다.
    raise NotImplementedError("TODO 4: step_plant")


class PlantSimulator(Node):
    """Integrate a first-, second- or third-order plant at a fixed rate."""

    def __init__(self) -> None:
        super().__init__("plant_simulator")
        self.declare_parameter("plant_order", 2)
        self.declare_parameter("gain_k", 1.4)
        self.declare_parameter("tau", 0.8)
        self.declare_parameter("omega_n", 1.8)
        self.declare_parameter("zeta", 0.45)
        self.declare_parameter("sample_period_sec", 0.01)
        self.declare_parameter("output_limit", 5.0)
        self.plant_order = int(self.get_parameter("plant_order").value)
        self.state = np.zeros(self.plant_order)
        self.control = 0.0
        self.disturbance = 0.0
        self.stopped = False
        self.create_subscription(Float64, "/d01/control", self._on_control, 10)
        self.create_subscription(Float64, "/d01/disturbance", self._on_disturbance, 10)
        self.output_publisher = self.create_publisher(Float64, "/d01/output", 10)
        period = float(self.get_parameter("sample_period_sec").value)
        self.create_timer(period, self._tick)

    def _on_control(self, message: Float64) -> None:
        self.control = float(message.data)

    def _on_disturbance(self, message: Float64) -> None:
        self.disturbance = float(message.data)

    def _tick(self) -> None:
        if not self.stopped:
            self.state = step_plant(
                self.state,
                self.control + self.disturbance,
                plant_order=self.plant_order,
                gain_k=float(self.get_parameter("gain_k").value),
                tau=float(self.get_parameter("tau").value),
                omega_n=float(self.get_parameter("omega_n").value),
                zeta=float(self.get_parameter("zeta").value),
                sample_period_sec=float(self.get_parameter("sample_period_sec").value),
                output_limit=float(self.get_parameter("output_limit").value),
            )
            limit = float(self.get_parameter("output_limit").value)
            if abs(float(self.state[0])) >= limit:
                self.stopped = True
                self.get_logger().error("output limit reached; plant stopped")
        message = Float64()
        message.data = float(self.state[0])
        self.output_publisher.publish(message)


def main() -> None:
    rclpy.init()
    node = PlantSimulator()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
