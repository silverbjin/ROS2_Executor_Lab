"""ROS 2 PID 노드 골격. 핵심 계산은 core.pid.PID를 사용한다."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class PidNode(Node):
    def __init__(self) -> None:
        super().__init__("lv2_d03_pid")
        self.declare_parameter("kp", 2.0)
        self.declare_parameter("ki", 1.0)
        self.declare_parameter("kd", 0.1)
        self.reference = 0.0
        self.measurement = 0.0
        self.create_subscription(Float64, "/d03/reference", self._on_reference, 10)
        self.create_subscription(Float64, "/d03/measurement", self._on_measurement, 10)
        self.publisher = self.create_publisher(Float64, "/d03/control", 10)
        self.create_timer(0.01, self._on_timer)

    def _on_reference(self, msg: Float64) -> None:
        self.reference = msg.data

    def _on_measurement(self, msg: Float64) -> None:
        self.measurement = msg.data

    def _on_timer(self) -> None:
        # 학생 TODO 1~2의 PID 코어를 연결하는 위치다.
        error = self.reference - self.measurement
        msg = Float64()
        msg.data = float(self.get_parameter("kp").value) * error
        self.publisher.publish(msg)


def main() -> None:
    rclpy.init()
    rclpy.spin(PidNode())
    rclpy.shutdown()
