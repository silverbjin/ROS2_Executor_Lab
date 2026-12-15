"""EX01: familiar Publisher; isolated educational topic."""
import argparse
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self, period):
        super().__init__('ch09_r02_talker')
        self.pub = self.create_publisher(String, '/ch09_r02/topic', 10)
        self.i = 0
        self.timer = self.create_timer(period, self.timer_callback)

    def timer_callback(self):
        msg = String(data=f'Hello World: {self.i}')
        self.pub.publish(msg)
        self.i += 1

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--period', type=float, default=0.5)
    a = p.parse_args()
    if not 0.01 <= a.period <= 2:
        p.error('period must be 0.01..2 seconds')
    rclpy.init()
    node = MinimalPublisher(a.period)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
