"""D06/D07 actual scan callbacks, stationary zero command, bounded work."""
import time, threading
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor,MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup,ReentrantCallbackGroup
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped
from .common import *

class ScanLoad(Node):
    def __init__(self,t,mode,delay):
        super().__init__("ch09_scan_load")
        self.t=t;self.mode=mode;self.delay=delay;self.active=False
        self.lock=threading.Lock();self.started=0
        self.control_group=self.default_callback_group
        self.scan_group=MutuallyExclusiveCallbackGroup() if mode=="split" else ReentrantCallbackGroup() if mode=="reentrant" else self.default_callback_group
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.sub=self.create_subscription(LaserScan,"/scan",self.scan,qos_profile_sensor_data,callback_group=self.scan_group)
        self.timer=self.create_timer(.05,self.control,callback_group=self.control_group)
    def scan(self,m):
        if not self.active:return
        with self.lock:
            if self.started>=4:return
            self.started+=1;task=self.started
        self.t.event("scan_start",task=task)
        if self.delay:time.sleep(self.delay)
        self.t.event("scan_end",task=task)
    def control(self):
        send(self,self.pub,0.)
        if self.active:self.t.event("control")

def d67(t,mode,delay):
    ex=SingleThreadedExecutor() if mode in ("single","short") else MultiThreadedExecutor(num_threads=4)
    a=Audit(t);n=ScanLoad(t,mode,delay)
    for x in (a,n):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a);wait(ex,lambda:n.pub.get_subscription_count()==1 and n.count_publishers("/scan")>0)
        n.active=True;spin_for(ex,3.3);n.active=False
        n.timer.cancel()
        require(ex.shutdown(timeout_sec=5),"executor shutdown")
        starts={r["task"]:r["ns"] for r in t.rows if r["event"]=="scan_start"}
        ends={r["task"]:r["ns"] for r in t.rows if r["event"]=="scan_end"}
        ticks=[r["ns"] for r in t.rows if r["event"]=="control"]
        require(len(starts)==len(ends)==4 and len(ticks)>=4,"incomplete load trace")
        overlap=sum(any(s<x<ends[k] for x in ticks) for k,s in starts.items())
        scan_overlap=sum(1 for k,s in starts.items() for j,u in starts.items() if k<j and max(s,u)<min(ends[k],ends[j]))
        result=dict(mode=mode,delay_s=delay,control_count=len(ticks),max_control_ms=max(gaps(t.rows,"control")),
                    scan_windows_with_control=overlap,scan_pair_overlap=scan_overlap,
                    scan_threads=sorted({r["tid"] for r in t.rows if r["event"]=="scan_start"}))
        if mode in ("single","default"):require(overlap==0 and result["max_control_ms"]>=450,"serialized load not observed")
        if mode=="split":require(overlap>0 and scan_overlap==0,"separate groups not observed")
        if mode=="reentrant":require(scan_overlap>0,"reentrant overlap not observed")
        return result
    finally:
        n.active=False;n.timer.cancel()
        destroy(ex,n,a)
