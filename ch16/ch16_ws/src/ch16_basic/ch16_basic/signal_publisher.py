"""D-01 baseline signal publisher (synthetic data only)."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class SignalPublisher(Node):
    def __init__(self):
        super().__init__("signal_publisher")
        self.declare_parameter("rate_hz", 10.0)
        rate = float(self.get_parameter("rate_hz").value)
        self.pub = self.create_publisher(String, "signal", 10)
        self.count = 0
        self.timer = self.create_timer(1.0 / rate, self.on_timer)
        print("READY node=signal_publisher", flush=True)

    def on_timer(self):
        msg = String()
        msg.data = f"signal={self.count}"
        self.pub.publish(msg)
        self.get_logger().debug(f"published {msg.data}")
        self.count += 1


def main():
    rclpy.init()
    node = SignalPublisher()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE node=signal_publisher published={node.count}", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
