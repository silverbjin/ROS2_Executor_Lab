"""watchdog 안전 정지(LAB-A5): heartbeat가 끊기면 정지 명령을 발행한다."""
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import String


class Watchdog(Node):
    def __init__(self):
        super().__init__("watchdog")
        self.declare_parameter("stale_sec", 1.0)
        self.stale_sec = float(self.get_parameter("stale_sec").value)
        self.last_seen = time.monotonic()
        self.stopped = False
        self.create_subscription(String, "heartbeat", self.on_hb, 10)
        self.safe_pub = self.create_publisher(Twist, "safe_cmd", 10)
        self.create_timer(0.2, self.check)
        print("READY watchdog", flush=True)

    def on_hb(self, msg):
        self.last_seen = time.monotonic()

    def check(self):
        stale = time.monotonic() - self.last_seen
        cmd = Twist()
        if stale > self.stale_sec:
            cmd.linear.x = 0.0
            if not self.stopped:
                self.stopped = True
                self.get_logger().error(f"heartbeat stale {stale:.2f}s: safe stop")
                print(f"SAFE_STOP stale={stale:.2f}", flush=True)
        else:
            cmd.linear.x = 0.5
        self.safe_pub.publish(cmd)


def main():
    rclpy.init()
    node = Watchdog()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        print("DONE watchdog", flush=True)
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
