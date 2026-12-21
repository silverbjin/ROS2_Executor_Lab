"""D-01/D-03 listener: prints every received synthetic signal."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class Listener(Node):
    def __init__(self):
        super().__init__("listener")
        self.count = 0
        self.sub = self.create_subscription(String, "signal", self.on_msg, 10)
        print("READY node=listener", flush=True)

    def on_msg(self, msg):
        self.count += 1
        print(f"RECEIVED data={msg.data}", flush=True)
        self.get_logger().debug(f"received {msg.data} count={self.count}")


def main():
    rclpy.init()
    node = Listener()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print(f"DONE node=listener received={node.count}", flush=True)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
