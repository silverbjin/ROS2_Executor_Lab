"""D08: deterministic compound-state race and mutex, using actual ROS callbacks."""
import threading,time
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from .common import *

class Race(Node):
    def __init__(self,t,locked):
        super().__init__("ch09_race")
        self.t=t;self.locked=locked;self.state=(0,0);self.lock=threading.Lock()
        self.barrier=threading.Barrier(2,timeout=3)
        self.groups=[MutuallyExclusiveCallbackGroup(),MutuallyExclusiveCallbackGroup()]
        self.demo_timers=[self.create_timer(.1,lambda i=i:self.update(i),callback_group=self.groups[i]) for i in range(2)]
        for timer in self.demo_timers:timer.cancel()
    def update(self,i):
        self.demo_timers[i].cancel()
        self.t.event("race_start",task=i)
        if self.locked:
            self.barrier.wait()
            with self.lock:
                x,y=self.state;self.t.event("read",task=i,x=x,y=y)
                time.sleep(.03);self.state=(x+1,y+10)
                self.t.event("write",task=i,x=self.state[0],y=self.state[1])
        else:
            x,y=self.state;self.t.event("read",task=i,x=x,y=y)
            self.barrier.wait()
            self.state=(x+1,y+10);self.t.event("write",task=i,x=self.state[0],y=self.state[1])
        self.t.event("race_end",task=i)

def d08(t,locked):
    ex=MultiThreadedExecutor(num_threads=4);a=Audit(t);n=Race(t,locked)
    for x in (a,n):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a)
        for timer in n.demo_timers:timer.reset()
        wait(ex,lambda:sum(r["event"]=="race_end" for r in t.rows)==2,5)
        require(n.state==((2,20) if locked else (1,10)),"unexpected compound state")
        return dict(locked=locked,expected=[2,20],actual=list(n.state),
                    callback_threads=sorted({r["tid"] for r in t.rows if r["event"]=="race_start"}))
    finally:destroy(ex,n,a)
