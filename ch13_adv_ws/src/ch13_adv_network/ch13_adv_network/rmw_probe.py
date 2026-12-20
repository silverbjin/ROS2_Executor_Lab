"""현재 RMW 식별자와 자기 송수신 확인 (LAB-A3)."""
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from rclpy.utilities import get_rmw_implementation_identifier
from std_msgs.msg import String


def main():
    rclpy.init()
    rmw = get_rmw_implementation_identifier()
    node = Node("rmw_probe")
    qos = QoSProfile(reliability=ReliabilityPolicy.RELIABLE,
                     history=HistoryPolicy.KEEP_LAST, depth=50)
    received = []
    node.create_subscription(String, "/ch13_adv/rmw_probe",
                             lambda m: received.append(m.data), qos)
    pub = node.create_publisher(String, "/ch13_adv/rmw_probe", qos)
    sent = 0
    end = time.time() + 4.0
    while rclpy.ok() and time.time() < end:
        if sent < 20:
            sent += 1
            pub.publish(String(data=f"seq={sent} t={time.time():.6f}"))
        rclpy.spin_once(node, timeout_sec=0.05)
        if len(received) >= 20:
            break
    print(f"RESULT rmw={rmw} sent={sent} received={len(received)}",
          flush=True)
    node.destroy_node()
    rclpy.try_shutdown()
