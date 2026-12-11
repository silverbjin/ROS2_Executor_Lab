"""B01 student scaffold; complete TODOs in order."""
from rclpy.node import Node
from geometry_msgs.msg import Twist
from .trace import TOPIC, Trace, guard, run_node

class VelocityPublisher(Node):
    def __init__(self):
        super().__init__('velocity_publisher')
        guard(self, TOPIC)
        self.trace = Trace('velocity_pub')
        # TODO P1: create publisher (Twist, TOPIC, history depth).
        self.pub = None
        # TODO P2: register timer with period and function reference.
        self.timer = None

    def tick(self):
        # TODO P3: create Twist and set both required components.
        msg = Twist()
        # TODO P4: publish msg through the registered endpoint.
        raise NotImplementedError("P3/P4")
        # Keep this supplied measurement instrumentation after publish.
        self.trace.emit('publish_after', linear=[msg.linear.x,msg.linear.y,msg.linear.z],
                        angular=[msg.angular.x,msg.angular.y,msg.angular.z])

def main(args=None):
    # TODO P5: remove ONLY the next gate after P1-P4 are complete.
    raise SystemExit("NOT_READY: B01 publisher TODO")
    run_node(VelocityPublisher,args)
