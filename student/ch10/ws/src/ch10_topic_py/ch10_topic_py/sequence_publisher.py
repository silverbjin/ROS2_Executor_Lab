import time
from rclpy.node import Node
from std_msgs.msg import Int64
from .trace import SEQ_TOPIC, Trace, guard, run_node

class SequencePublisher(Node):
    def __init__(self):
        super().__init__('sequence_publisher')
        guard(self,SEQ_TOPIC)
        self.trace=Trace('sequence_pub')
        self.pub=self.create_publisher(Int64,SEQ_TOPIC,10)
        self.seq=0
        self.match_count=0
        self.deadline=time.monotonic()+15
        self.ready_timer=self.create_timer(0.1,self.readiness_poll)
    def readiness_poll(self):
        if time.monotonic()>self.deadline:
            raise RuntimeError('Discovery timeout')
        self.match_count=self.match_count+1 if self.pub.get_subscription_count()==1 else 0
        if self.match_count==3:
            self.ready_timer.cancel()
            self.trace.emit('ready')
            self.deadline=time.monotonic()+15
            self.timer=self.create_timer(0.05,self.tick)
    def tick(self):
        if time.monotonic()>self.deadline:
            raise RuntimeError('Sender timeout')
        msg=Int64(data=self.seq+1)
        self.trace.emit('publish_before',seq=msg.data)
        self.pub.publish(msg)
        self.trace.emit('publish_after',seq=msg.data)
        self.seq+=1
        if self.seq==200:
            self.timer.cancel()
            self.trace.emit('publish_done')
            self.finish_timer=self.create_timer(5.0,self.finish)
    def finish(self):
        self.finish_timer.cancel()
        self.trace.emit('drain_done')
        raise KeyboardInterrupt

def main(args=None):
    run_node(SequencePublisher,args)
