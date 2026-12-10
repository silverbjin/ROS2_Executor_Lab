"""D05: 20ms control / 50ms request / 1Hz status, bounded 80ms workload."""
import time
from concurrent.futures import ThreadPoolExecutor
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped
from .common import *

class MultiRate(Node):
    def __init__(self,t,mode):
        super().__init__("ch09_multirate")
        self.t=t;self.mode=mode;self.snapshot=None;self.future=None
        self.worker=ThreadPoolExecutor(max_workers=1) if mode=="worker" else None
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.sub=self.create_subscription(LaserScan,"/scan",self.on_scan,qos_profile_sensor_data)
        self.demo_timers=[self.create_timer(.02,self.control),self.create_timer(.05,self.request),self.create_timer(1.,self.status)]
        for timer in self.demo_timers:timer.cancel()
    def on_scan(self,m):self.snapshot=tuple(m.ranges)
    def control(self):
        send(self,self.pub,0.);self.t.event("control")
    def status(self):self.t.event("status")
    def process(self,snapshot):
        self.t.event("vision_start")
        time.sleep(.08)
        count=len(snapshot)
        self.t.event("vision_end",samples=count)
        return count
    def request(self):
        self.t.event("request")
        if self.snapshot is None:return
        if self.worker is None:self.process(self.snapshot);return
        if self.future is not None:
            if not self.future.done():self.t.event("coalesced");return
            self.t.event("result",samples=self.future.result())
        self.future=self.worker.submit(self.process,self.snapshot)

def d05(t,mode):
    ex=SingleThreadedExecutor();a=Audit(t);n=MultiRate(t,mode)
    for x in (a,n):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a)
        wait(ex,lambda:n.snapshot is not None and n.pub.get_subscription_count()==1)
        start_sim=a.clock;start=time.monotonic()
        for timer in n.demo_timers:timer.reset()
        spin_for(ex,3.2)
        for timer in n.demo_timers:timer.cancel()
        if n.worker:n.worker.shutdown(wait=True)
        result=dict(mode=mode,control_count=sum(r["event"]=="control" for r in t.rows),
                    max_control_ms=max(gaps(t.rows,"control")),requests=sum(r["event"]=="request" for r in t.rows),
                    coalesced=sum(r["event"]=="coalesced" for r in t.rows),
                    status_count=sum(r["event"]=="status" for r in t.rows),
                    vision_count=sum(r["event"]=="vision_end" for r in t.rows),
                    sim_elapsed_s=a.clock-start_sim,wall_elapsed_s=time.monotonic()-start)
        require(result["vision_count"]>=5 and result["status_count"]>=2,"insufficient timer activity")
        if mode=="direct":require(result["max_control_ms"]>=75,"blocking not reproduced")
        else:require(result["coalesced"]>0 and result["control_count"]>100,"worker/coalescing not observed")
        return result
    finally:
        for timer in n.demo_timers:timer.cancel()
        if n.worker:n.worker.shutdown(wait=True)
        send(n,n.pub,0.);destroy(ex,n,a)
