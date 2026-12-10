import csv, math, os, sys, time, threading, json, statistics
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor, MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan

class Pilot(Node):
    def __init__(self, mode, out):
        super().__init__('ch09_'+mode)
        self.mode=mode
        self.rows=[]
        self.lock=threading.Lock()
        self.pub=self.create_publisher(TwistStamped,'/cmd_vel',10)
        self.scan_count=0
        self.odom_count=0
        self.pos=None
        self.motion=False
        self.deadline=0.0
        self.control_group=MutuallyExclusiveCallbackGroup() if mode=='split' else self.default_callback_group
        self.vision_group=MutuallyExclusiveCallbackGroup() if mode=='split' else self.default_callback_group
        self.scan_sub=self.create_subscription(LaserScan,'/scan',self.on_scan,qos_profile_sensor_data,callback_group=self.control_group)
        self.odom_sub=self.create_subscription(Odometry,'/odom',self.on_odom,qos_profile_sensor_data,callback_group=self.control_group)
        self.control=self.create_timer(.020,self.on_control,callback_group=self.control_group)
        self.vision=self.create_timer(.250,self.on_vision,callback_group=self.vision_group)
        self.vision.cancel()
    def event(self, name):
        with self.lock: self.rows.append((time.monotonic_ns(),name,threading.get_native_id()))
    def on_scan(self,msg): self.scan_count+=1
    def on_odom(self,msg):
        self.odom_count+=1
        p=msg.pose.pose.position
        self.pos=(p.x,p.y)
    def send(self,speed):
        msg=TwistStamped()
        msg.header.stamp=self.get_clock().now().to_msg()
        msg.twist.linear.x=speed
        self.pub.publish(msg)
    def on_control(self):
        if self.motion: self.event('control')
        self.send(.08 if self.motion and time.monotonic()<self.deadline else 0.0)
    def on_vision(self):
        if not self.motion:return
        self.event('vision_start')
        time.sleep(.080)
        self.event('vision_end')

def drive(ex,seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end: ex.spin_once(timeout_sec=.02)

def trial(mode,out):
    n=Pilot(mode,out)
    ex=SingleThreadedExecutor() if mode=='single' else MultiThreadedExecutor(num_threads=4)
    ex.add_node(n)
    try:
        limit=time.monotonic()+22
        while (n.scan_count<3 or n.odom_count<3 or n.pub.get_subscription_count()<1) and time.monotonic()<limit:
            ex.spin_once(timeout_sec=.05)
        if n.scan_count<3 or n.odom_count<3 or n.pub.get_subscription_count()<1:
            raise RuntimeError(f'NOT_READY scan={n.scan_count} odom={n.odom_count} cmd_sub={n.pub.get_subscription_count()}')
        drive(ex,.5)
        start=n.pos; s0=n.scan_count; o0=n.odom_count
        n.motion=True; n.deadline=time.monotonic()+4
        n.vision.reset()
        drive(ex,4)
        n.motion=False; n.vision.cancel()
        drive(ex,1)
        n.send(0.0)
        finish=n.pos
        ex.shutdown(timeout_sec=3)
        rows=sorted(n.rows)
        with open(os.path.join(out,mode+'.csv'),'w',newline='') as f:
            w=csv.writer(f);w.writerow(['monotonic_ns','event','native_tid']);w.writerows(rows)
        ticks=[t for t,e,_ in rows if e=='control']
        gaps=[(b-a)/1e6 for a,b in zip(ticks,ticks[1:])]
        vstart=[t for t,e,_ in rows if e=='vision_start']; vend=[t for t,e,_ in rows if e=='vision_end']
        durations=[(b-a)/1e6 for a,b in zip(vstart,vend)]
        overlap=sum(any(a<t<b for t in ticks) for a,b in zip(vstart,vend))
        print(json.dumps(dict(mode=mode,control_count=len(ticks),median_ms=round(statistics.median(gaps),3),max_ms=round(max(gaps),3),over_40ms=sum(g>40 for g in gaps),vision_runs=len(vstart),vision_median_ms=round(statistics.median(durations),3),vision_windows_with_control=overlap,scan_count=n.scan_count-s0,odom_count=n.odom_count-o0,odom_delta_m=round(math.dist(start,finish),4),start=start,end=finish)),flush=True)
    finally:
        n.motion=False
        n.vision.cancel()
        ex.shutdown(timeout_sec=3)
        n.send(0.0)
        n.destroy_node()
rclpy.init()
try:
    for mode in ['single','default','split']:trial(mode,sys.argv[1])
finally:rclpy.shutdown()
