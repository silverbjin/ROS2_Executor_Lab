#!/usr/bin/env python3
"""D02 independent order and controller nodes; never use on physical hardware."""
import argparse
import json
import time
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from std_msgs.msg import String
from geometry_msgs.msg import TwistStamped
from model import OrderState, VALID_ORDER

TOPIC="/ch09/order"
def log(event, **fields):
    print(json.dumps(dict(ns=time.monotonic_ns(),event=event,**fields)),flush=True)

class OrderNode(Node):
    def __init__(self):
        super().__init__("ch09_order")
        self.pub=self.create_publisher(String,TOPIC,10)
        self.timer=self.create_timer(.2,self.publish_order)
    def publish_order(self):
        msg=String(data=VALID_ORDER)
        self.pub.publish(msg)
        log("order_sent",value=msg.data)

class Controller(Node):
    def __init__(self):
        super().__init__("ch09_controller")
        self.state=OrderState()
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.sub=self.create_subscription(String,TOPIC,self.on_order,10)
        self.timer=self.create_timer(.1,self.on_timer)
    def on_order(self,msg):
        self.state.receive(msg.data,time.monotonic())
        log("order_received",value=msg.data)
    def send(self,speed):
        msg=TwistStamped()
        msg.header.stamp=self.get_clock().now().to_msg()
        msg.twist.linear.x=speed
        self.pub.publish(msg)
        log("command",speed=speed)
    def on_timer(self):
        self.send(self.state.speed(time.monotonic()))

class Monitor(Node):
    def __init__(self):
        super().__init__("ch09_monitor")
        self.sub=self.create_subscription(String,TOPIC,self.on_order,10)
    def on_order(self,msg):log("monitor_received",value=msg.data)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("role",choices=("order","controller","monitor"))
    args=p.parse_args()
    rclpy.init()
    node={"order":OrderNode,"controller":Controller,"monitor":Monitor}[args.role]()
    try:rclpy.spin(node)
    except (KeyboardInterrupt,ExternalShutdownException):pass
    finally:
        # Normal order loss is handled in timer. SIGINT can invalidate ROS context.
        if rclpy.ok() and isinstance(node,Controller):node.send(0.0)
        node.destroy_node()
        if rclpy.ok():rclpy.shutdown()
if __name__=="__main__":main()
