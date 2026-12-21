"""합성 신호원: /ch16_adv/signal 10Hz. delay_every로 주기 지연 주입(LAB-A8)."""
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class SignalSource(Node):
    def __init__(self):
        super().__init__("signal_source")
        self.declare_parameter("rate_hz", 10.0)
        self.declare_parameter("delay_every", 0)
        self.declare_parameter("delay_sec", 0.5)
        rate = float(self.get_parameter("rate_hz").value)
        self.delay_every = int(self.get_parameter("delay_every").value)
        self.delay_sec = float(self.get_parameter("delay_sec").value)
        self.pub = self.create_publisher(String, "signal", 10)
        self.count = 0
        self.create_timer(1.0 / rate, self.tick)
        print("READY signal_source", flush=True)

    def tick(self):
        self.count += 1
        if self.delay_every and self.count % self.delay_every == 0:
            time.sleep(self.delay_sec)
        msg = String()
        msg.data = f"signal={self.count}"
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = SignalSource()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE signal_source count={node.count}", flush=True)
        try:
            node.destroy_node()
        except Exception:
            pass
        try:
            rclpy.shutdown()
        except Exception:
            pass


if __name__ == "__main__":
    main()
