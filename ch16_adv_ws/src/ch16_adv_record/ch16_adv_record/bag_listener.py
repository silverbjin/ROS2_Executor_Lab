"""bag 재생 수신 카운터(LAB-A2). 수신할 때마다 누적 건수를 출력한다."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class BagListener(Node):
    def __init__(self):
        super().__init__("bag_listener")
        self.count = 0
        self.create_subscription(String, "signal", self.on_msg, 10)
        print("READY bag_listener", flush=True)

    def on_msg(self, msg):
        self.count += 1
        print(f"RECEIVED count={self.count} {msg.data}", flush=True)


def main():
    rclpy.init()
    node = BagListener()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE bag_listener count={node.count}", flush=True)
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
