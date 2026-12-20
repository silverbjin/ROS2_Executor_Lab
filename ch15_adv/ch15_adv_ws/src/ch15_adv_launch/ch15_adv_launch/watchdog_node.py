"""heartbeat 감시: 끊기면 안전 정지 신호를 낸다 (LAB-A4)."""
import argparse, sys, time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Watchdog(Node):
    def __init__(self, topic, timeout):
        super().__init__("watchdog")
        self.timeout = timeout
        self.last = None
        self.received = 0
        self.alarms = 0
        self.alarmed = False
        self.create_subscription(String, topic, self.on_msg, 10)
        self.stop_pub = self.create_publisher(String, "/safety_stop", 10)
        self.create_timer(0.2, self.check)
        print(f"READY node=/watchdog topic={topic} timeout_sec={timeout}",
              flush=True)
    def on_msg(self, msg):
        self.last = time.monotonic()
        self.received += 1
        self.alarmed = False
    def check(self):
        if self.last is None or self.alarmed:
            return
        stale = time.monotonic() - self.last
        if stale > self.timeout:
            self.alarmed = True
            self.alarms += 1
            msg = String(); msg.data = "STOP heartbeat stale"
            self.stop_pub.publish(msg)
            print(f"WATCHDOG_ALARM stale_sec={stale:.2f} "
                  "action=safety_stop_published", flush=True)

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--topic", default="/core/heartbeat")
    p.add_argument("--timeout-sec", type=float, default=2.0)
    p.add_argument("--duration", type=float, default=10.0)
    a, ros_args = p.parse_known_args(args)
    rclpy.init(args=ros_args)
    node = Watchdog(a.topic, a.timeout_sec)
    end = time.monotonic() + a.duration
    try:
        while rclpy.ok() and time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.2)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    print(f"RESULT watchdog received={node.received} alarms={node.alarms}",
          flush=True)
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
    return 0

if __name__ == "__main__":
    sys.exit(main())
