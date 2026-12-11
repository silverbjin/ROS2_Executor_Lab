"""B02 student scaffold; complete TODOs in order."""
import os
import time
from rclpy.node import Node
from geometry_msgs.msg import Twist
from .trace import TOPIC, Trace, guard, run_node

class VelocitySubscriber(Node):
    def __init__(self):
        super().__init__('velocity_subscriber')
        guard(self, TOPIC)
        depth = self.declare_parameter('depth',10).value
        self.delay_s = self.declare_parameter('delay_s',0.0).value
        if depth not in (1,10) or self.delay_s not in (0.0,0.3):
            raise ValueError('Invalid depth/delay')
        self.trace = Trace('velocity_sub')
        self.ordinal = 0
        # TODO S1: register subscription with the callback reference.
        self.sub = None

    def on_cmd(self,msg):
        self.ordinal += 1
        data = dict(ordinal=self.ordinal,linear=[msg.linear.x,msg.linear.y,msg.linear.z],
                    angular=[msg.angular.x,msg.angular.y,msg.angular.z])
        self.trace.emit('callback_entry',**data)
        if os.getenv('CH10_QUIET') != '1':
            # TODO S2: log the received forward and angular components with units.
            raise NotImplementedError("S2")
        if self.delay_s:
            time.sleep(self.delay_s)
        self.trace.emit('callback_end',**data)

def main(args=None):
    # TODO S3: remove ONLY the next gate after S1-S2 are complete.
    raise SystemExit("NOT_READY: B02 subscriber TODO")
    run_node(VelocitySubscriber,args)
