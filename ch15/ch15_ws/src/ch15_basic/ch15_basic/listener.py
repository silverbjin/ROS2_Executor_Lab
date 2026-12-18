import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Listener(Node):
    def __init__(self):
        super().__init__("listener")
        self.declare_parameter("topic", "chatter")
        topic = self.get_parameter("topic").value
        self.sub = self.create_subscription(String, topic, self.cb, 10)
        print(f"READY node=listener topic={topic}", flush=True)
    def cb(self, msg):
        print(f"RECEIVED data={msg.data}", flush=True)

def main(args=None):
    rclpy.init(args=args)
    node = Listener()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
