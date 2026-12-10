"""Shared simulation-only helpers. Run as python -m gazebo_demo.p07.stages."""
import json, math, threading, time
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from rosgraph_msgs.msg import Clock
from gazebo_demo.p05.model import front_distance

class Trace:
    def __init__(self,path):
        self.f=Path(path).open("w",buffering=1)
        self.lock=threading.Lock()
        self.rows=[]
    def event(self,event,**kw):
        with self.lock:
            row=dict(ns=time.monotonic_ns(),tid=threading.get_native_id(),event=event,**kw)
            self.rows.append(row);self.f.write(json.dumps(row)+"\n")
    def close(self):self.f.close()

class Audit(Node):
    def __init__(self,trace):
        super().__init__("ch09_audit")
        self.t=trace;self.pose=None;self.odom_at=0.;self.clock=None;self.scan_count=0
        self.odom_sub=self.create_subscription(Odometry,"/odom",self.odom,qos_profile_sensor_data)
        self.clock_sub=self.create_subscription(Clock,"/clock",self.on_clock,qos_profile_sensor_data)
        self.scan_sub=self.create_subscription(LaserScan,"/scan",self.scan,qos_profile_sensor_data)
    def odom(self,m):
        p=m.pose.pose.position
        self.pose=(p.x,p.y,m.twist.twist.linear.x);self.odom_at=time.monotonic()
        self.t.event("odom",x=p.x,y=p.y,v=self.pose[2])
    def on_clock(self,m):self.clock=m.clock.sec+m.clock.nanosec/1e9
    def scan(self,m):self.scan_count+=1

def send(node,pub,speed):
    m=TwistStamped();m.header.stamp=node.get_clock().now().to_msg()
    m.twist.linear.x=float(speed);pub.publish(m)

def spin_for(ex,seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:ex.spin_once(timeout_sec=.02)

def wait(ex,predicate,seconds=12):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        ex.spin_once(timeout_sec=.02)
        if predicate():return
    raise RuntimeError("bounded readiness/condition timeout")

def ready(ex,a):
    wait(ex,lambda:a.pose is not None and a.scan_count>=3 and a.clock is not None,20)

def stationary(ex,a):
    wait(ex,lambda:a.pose is not None and abs(a.pose[2])<.015 and time.monotonic()-a.odom_at<.4,4)

def distance(p,q):return math.hypot(p[0]-q[0],p[1]-q[1])

def gaps(rows,name):
    ticks=[r["ns"] for r in rows if r["event"]==name]
    return [(b-a)/1e6 for a,b in zip(ticks,ticks[1:])]

def require(ok,why):
    if not ok:raise RuntimeError(why)

def destroy(ex,*nodes):
    if not ex.shutdown(timeout_sec=5):raise RuntimeError("executor shutdown incomplete")
    for n in nodes:n.destroy_node()
