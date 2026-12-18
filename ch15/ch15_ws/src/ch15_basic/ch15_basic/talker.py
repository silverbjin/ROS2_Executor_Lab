import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__("talker")
        self.declare_parameter("message_prefix", "hello")
        self.declare_parameter("period_sec", 0.5)
        prefix = self.get_parameter("message_prefix").value
        period = float(self.get_parameter("period_sec").value)
        self.prefix = prefix
        self.count = 0
        self.pub = self.create_publisher(String, "chatter", 10)
        self.timer = self.create_timer(period, self.tick)
        print(f"READY node=talker prefix={prefix} period={period}", flush=True)
    def tick(self):
        self.count += 1
        msg = String(); msg.data = f"{self.prefix} {self.count}"
        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = Talker()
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
