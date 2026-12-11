import time
from rclpy.node import Node
from std_msgs.msg import Int64
from .trace import SEQ_TOPIC,Trace,guard,run_node

class SequenceSubscriber(Node):
    def __init__(self):
        super().__init__('sequence_subscriber')
        guard(self,SEQ_TOPIC)
        depth=self.declare_parameter('depth',10).value
        self.delay_s=self.declare_parameter('delay_s',0.0).value
        if depth not in (1,10) or self.delay_s not in (0.0,0.3):
            raise ValueError('Invalid depth/delay')
        self.trace=Trace('sequence_sub')
        self.sub=self.create_subscription(Int64,SEQ_TOPIC,self.on_seq,depth)
    def on_seq(self,msg):
        self.trace.emit('callback_entry',seq=msg.data)
        if self.delay_s:
            time.sleep(self.delay_s)
        self.trace.emit('callback_end',seq=msg.data)

def main(args=None):
    run_node(SequenceSubscriber,args)
