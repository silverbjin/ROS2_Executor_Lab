"""D03 actual LiDAR guard; D04 spin demonstration with stationary robot."""
import time
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped
from .common import *
from .model import safe_speed

class Guard(Node):
    def __init__(self,t,a):
        super().__init__("ch09_guard")
        self.t=t;self.a=a;self.sample=None;self.enabled=False;self.last=0.;self.sub=None
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.connect()
        self.timer=self.create_timer(.05,self.control)
    def connect(self):self.sub=self.create_subscription(LaserScan,"/scan",self.on_scan,qos_profile_sensor_data)
    def on_scan(self,m):
        d=front_distance(m.ranges,m.angle_min,m.angle_increment,m.range_min,m.range_max)
        self.sample=None if d is None else (d,time.monotonic())
        self.t.event("scan",distance=d)
    def control(self):
        v=safe_speed(time.monotonic(),self.sample,self.a.odom_at) if self.enabled else 0.
        send(self,self.pub,v);self.last=v
        self.t.event("control",speed=v)

def d03(t):
    ex=SingleThreadedExecutor();a=Audit(t);n=Guard(t,a)
    for x in (a,n):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a)
        wait(ex,lambda:n.sample is not None and n.pub.get_subscription_count()==1)
        p=a.pose;require(n.sample[0]>1.05,"initial clearance")
        n.enabled=True;wait(ex,lambda:n.last>0);spin_for(ex,.7)
        require(distance(p,a.pose)>.01,"no motion")
        n.destroy_subscription(n.sub);n.sub=None;t.event("scan_disconnected")
        wait(ex,lambda:n.last==0,2);stationary(ex,a);loss=a.pose;t.event("freshness_stop",x=loss[0],v=loss[2])
        n.connect();t.event("scan_reconnected")
        wait(ex,lambda:n.last>0,4)
        wait(ex,lambda:n.last==0 and n.sample is not None and n.sample[0]<=1.05,9)
        stationary(ex,a);n.enabled=False;spin_for(ex,.3)
        end=a.pose;t.event("obstacle_stop",x=end[0],v=end[2],distance=n.sample[0])
        require(.02<distance(p,end)<.5,"motion bound")
        return dict(displacement_m=distance(p,end),freshness_stop_v=loss[2],obstacle_stop_v=end[2],distance_m=n.sample[0])
    finally:
        n.enabled=False;send(n,n.pub,0.);spin_for(ex,.3);destroy(ex,n,a)

class Passive(Node):
    def __init__(self,t):
        super().__init__("ch09_no_spin")
        self.n=0;self.t=t
        self.sub=self.create_subscription(LaserScan,"/scan",self.cb,qos_profile_sensor_data)
    def cb(self,m):self.n+=1;self.t.event("passive_callback",count=self.n)

def d04(t):
    ex=SingleThreadedExecutor();a=Audit(t);n=Passive(t);ex.add_node(a)
    try:
        ready(ex,a);stationary(ex,a)
        wait(ex,lambda:n.count_publishers("/scan")>0 and any(name==n.get_name() for name,_ in a.get_node_names_and_namespaces()))
        before=a.scan_count;spin_for(ex,1.)
        t.event("no_spin",count=n.n,audit_delta=a.scan_count-before)
        require(n.n==0 and a.scan_count>before,"no-spin contrast")
        ex.add_node(n);wait(ex,lambda:n.n>=3);t.event("spin_enabled",count=n.n)
        # An empty executor's timeout bounds waiting for ready work, not callback duration.
        idle=SingleThreadedExecutor();s=time.monotonic();idle.spin_once(timeout_sec=.1);elapsed=(time.monotonic()-s)*1000;idle.shutdown()
        require(elapsed>=70,"empty wait too short")
        return dict(no_spin=0,with_spin=n.n,empty_wait_ms=elapsed)
    finally:destroy(ex,n,a)
