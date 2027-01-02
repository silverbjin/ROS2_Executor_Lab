"""CSV metrics logger for LV2-D01."""

from __future__ import annotations

import csv
from pathlib import Path

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class MetricsLogger(Node):
    """Record the latest D01 signals at the sample period."""

    def __init__(self) -> None:
        super().__init__("metrics_logger")
        self.declare_parameter("output_csv", "d01_log.csv")
        self.declare_parameter("duration_sec", 10.0)
        self.declare_parameter("sample_period_sec", 0.01)
        self.values = {"reference": 0.0, "control": 0.0, "output": 0.0, "error": 0.0, "disturbance": 0.0}
        self.elapsed = 0.0
        for name in self.values:
            self.create_subscription(
                Float64,
                f"/d01/{name}",
                lambda message, key=name: self.values.__setitem__(key, float(message.data)),
                10,
            )
        output_path = Path(str(self.get_parameter("output_csv").value))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.stream = output_path.open("w", newline="", encoding="utf-8")
        self.writer = csv.DictWriter(
            self.stream,
            fieldnames=["time", "reference", "control", "output", "error", "disturbance"],
        )
        self.writer.writeheader()
        self.create_timer(float(self.get_parameter("sample_period_sec").value), self._tick)

    def _tick(self) -> None:
        period = float(self.get_parameter("sample_period_sec").value)
        self.writer.writerow({"time": round(self.elapsed, 6), **self.values})
        self.elapsed += period
        if self.elapsed >= float(self.get_parameter("duration_sec").value):
            self.stream.flush()
            self.stream.close()
            rclpy.shutdown()


def main() -> None:
    rclpy.init()
    node = MetricsLogger()
    try:
        rclpy.spin(node)
    finally:
        if not node.stream.closed:
            node.stream.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
