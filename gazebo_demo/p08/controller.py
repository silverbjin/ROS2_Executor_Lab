"""P08 ROS controller, simulation only. UI and controller are separate processes."""
import argparse,json,math,time,threading
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan,Image
from std_msgs.msg import String
from std_srvs.srv import Trigger
from gazebo_demo.p07.common import Trace
from gazebo_demo.p07.model import mean_sample
from .contract import *

ORDER="/ch09/p08/order"; STATUS="/ch09/p08/status"; KITCHEN="/ch09/p08/kitchen"
TERMINAL=("COMPLETE","FAULT","STOPPED")
class Controller(Node):
    def __init__(self,t,scenario):
        super().__init__("p08_controller")
        self.t=t;self.scenario=scenario;self.lock=threading.Lock()
        self.snap=Snapshot();self.origin=None;self.image=None;self.future=None
        self.pool=ThreadPoolExecutor(max_workers=1);self.work=None
        self.state="IDLE";self.reason="";self.job=None;self.table=None;self.started=None
        self.request_at=None;self.target=None;self.terminal_at=None;self.last=(0.,0.)
        self.progress_at=None;self.progress_pose=None;self.arrival_at=None;self.status_count=0
        self.last_control_at=None;self.control_gap_ms=None;self.control_max_ms=0.
        self.group_control=MutuallyExclusiveCallbackGroup();self.group_sensor=MutuallyExclusiveCallbackGroup()
        self.group_image=MutuallyExclusiveCallbackGroup();self.group_service=MutuallyExclusiveCallbackGroup()
        self.group_order=MutuallyExclusiveCallbackGroup();self.group_status=MutuallyExclusiveCallbackGroup()
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.status_pub=self.create_publisher(String,STATUS,10)
        self.scan_sub=self.create_subscription(LaserScan,"/scan",self.scan_cb,qos_profile_sensor_data,callback_group=self.group_sensor)
        self.odom_sub=self.create_subscription(Odometry,"/odom",self.odom_cb,qos_profile_sensor_data,callback_group=self.group_sensor)
        self.image_sub=self.create_subscription(Image,"/camera/image_raw",self.image_cb,qos_profile_sensor_data,callback_group=self.group_image)
        self.order_sub=self.create_subscription(String,ORDER,self.order_cb,10,callback_group=self.group_order)
        self.client=self.create_client(Trigger,KITCHEN,callback_group=self.group_service)
        self.srv=self.create_service(Trigger,KITCHEN,self.kitchen,callback_group=self.group_service_server())
        self.control_timer=self.create_timer(.02,self.control,callback_group=self.group_control)
        self.worker_timer=self.create_timer(.05,self.vision,callback_group=self.group_image)
        self.status_timer=self.create_timer(1.,self.status,callback_group=self.group_status)
    def group_service_server(self):
        self.group_kitchen=MutuallyExclusiveCallbackGroup();return self.group_kitchen
    def kitchen(self,req,res):
        self.t.event("kitchen_start")
        if self.scenario=="service_timeout":time.sleep(2.)
        res.success=True;res.message="ready";self.t.event("kitchen_end");return res
    def order_cb(self,m):
        try:d=json.loads(m.data);kind=d["kind"];job=d["id"]
        except (ValueError,KeyError,TypeError):return
        with self.lock:
            if kind=="START" and self.state=="IDLE" and self.job is None and d.get("table") in TABLES:
                self.job=job;self.table=d["table"];self.snap=replace(self.snap,order_at=time.monotonic());self.t.event("order_accepted",job=job,table=self.table)
            elif job==self.job and kind=="HEARTBEAT":self.snap=replace(self.snap,order_at=time.monotonic())
            elif job==self.job and kind=="STOP" and self.state not in TERMINAL:self.stop_requested=True
            elif kind=="START":self.t.event("duplicate_rejected",job=job)
    def odom_cb(self,m):
        q=m.pose.pose.orientation;p=m.pose.pose.position
        yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        with self.lock:
            if self.origin is None:self.origin=(p.x,p.y,yaw)
            ox,oy,oyaw=self.origin
            dx,dy=p.x-ox,p.y-oy
            pose=(math.cos(oyaw)*dx+math.sin(oyaw)*dy,-math.sin(oyaw)*dx+math.cos(oyaw)*dy,wrap(yaw-oyaw),m.twist.twist.linear.x,m.twist.twist.angular.z)
            self.snap=replace(self.snap,pose=pose,odom_at=time.monotonic())
        self.t.event("odom",pose=pose,stamp=m.header.stamp.sec+m.header.stamp.nanosec/1e9)
    def scan_cb(self,m):
        entry_ns=time.monotonic_ns()
        val=scan_clearances(m.ranges,m.angle_min,m.angle_increment,m.range_min,m.range_max)
        with self.lock:self.snap=replace(self.snap,scan=val,scan_at=time.monotonic())
        self.t.event("scan",entry_ns=entry_ns,clearances=val,stamp=m.header.stamp.sec+m.header.stamp.nanosec/1e9)
    def image_cb(self,m):
        if m.data:
            with self.lock:self.image=(m.data,time.monotonic(),m.width,m.height,m.encoding)
    def vision(self):
        if self.work is not None:
            if not self.work.done():self.t.event("vision_coalesced");return
            avg,at,w,h,encoding=self.work.result();self.work=None
            with self.lock:self.snap=replace(self.snap,image_at=at)
            self.t.event("image",sample_mean=avg,width=w,height=h,encoding=encoding,received_at=at)
        with self.lock:
            item=self.image;self.image=None
        if item is not None:
            def process():
                self.t.event("vision_start");data,at,w,h,encoding=item
                avg=mean_sample(data);self.t.event("vision_end");return avg,at,w,h,encoding
            self.work=self.pool.submit(process)
    def transition(self,state,reason=""):
        self.state=state;self.reason=reason;self.t.event("state",state=state,reason=reason,pose=self.snap.pose)
        if state in TERMINAL:self.terminal_at=time.monotonic()
    def publish(self,v,w):
        m=TwistStamped();m.header.stamp=self.get_clock().now().to_msg()
        m.twist.linear.x=v;m.twist.angular.z=w;self.pub.publish(m);self.last=(v,w)
    def control(self):
        v=w=0.
        self.t.event("control_entry")
        # State machine and snapshot read protected together; no blocking service or image work here.
        with self.lock:
            now=time.monotonic();s=self.snap
            if self.last_control_at is not None:
                self.control_gap_ms=(now-self.last_control_at)*1000
                if self.state in ("TO_TABLE","AT_TABLE","RETURN_HOME"):self.control_max_ms=max(self.control_max_ms,self.control_gap_ms)
            self.last_control_at=now
            if getattr(self,"stop_requested",False) and self.state not in TERMINAL:self.transition("STOPPED","operator_stop")
            if self.state=="IDLE" and self.job is not None:
                if self.client.service_is_ready():
                    self.future=self.client.call_async(Trigger.Request());self.request_at=now;self.transition("WAIT_KITCHEN")
            if self.state=="WAIT_KITCHEN":
                if now-self.request_at>1.5:self.transition("FAULT","service_timeout")
                elif self.future.done():
                    if self.future.result().success:self.transition("READY")
                    else:self.transition("FAULT","kitchen_rejected")
            if self.state=="READY":
                if guard(now,s,0.,0.) is None and self.pub.get_subscription_count()==1:
                    self.started=now;self.progress_at=now;self.progress_pose=s.pose
                    self.target=route(self.table)[0];self.transition("TO_TABLE")
                elif now-self.request_at>10:self.transition("FAULT","ready_timeout")
            if self.state in ("TO_TABLE","RETURN_HOME","AT_TABLE"):
                why=guard(now,s,0.,0.)
                if why:self.transition("FAULT",why)
                elif now-self.started>150:self.transition("FAULT","trip_timeout")
                elif self.state=="AT_TABLE":
                    if now-self.arrival_at>=1. and abs(s.pose[3])<.015 and abs(s.pose[4])<.03:
                        self.target=(0.,0.);self.progress_pose=s.pose;self.progress_at=now;self.transition("RETURN_HOME")
                else:
                    if self.scenario=="sensor" and self.state=="TO_TABLE" and math.hypot(*s.pose[:2])>.035 and self.scan_sub is not None:
                        # Fault injection is isolated to this test scenario.
                        self.destroy_subscription(self.scan_sub);self.scan_sub=None;self.t.event("scan_disconnect")
                    v,w,done=command(s.pose,self.target,0.)
                    why=guard(now,s,v,w)
                    if why:self.transition("FAULT",why);v=w=0.
                    elif done:
                        v=w=0.
                        if abs(s.pose[3])<.015 and abs(s.pose[4])<.03:
                            if self.state=="TO_TABLE":self.arrival_at=now;self.transition("AT_TABLE")
                            else:self.transition("COMPLETE")
                    else:
                        q=self.progress_pose
                        if math.hypot(s.pose[0]-q[0],s.pose[1]-q[1])>.008 or abs(wrap(s.pose[2]-q[2]))>.04:
                            self.progress_pose=s.pose;self.progress_at=now
                        elif now-self.progress_at>5:self.transition("FAULT","no_progress");v=w=0.
            if self.state in TERMINAL:v=w=0.
            self.publish(v,w)
            self.t.event("control",state=self.state,v=v,w=w,reason=self.reason,pose=s.pose,scan=s.scan,scan_age=None if s.scan_at is None else now-s.scan_at,odom_age=None if s.odom_at is None else now-s.odom_at,image_age=None if s.image_at is None else now-s.image_at,order_age=None if s.order_at is None else now-s.order_at)
    def status(self):
        with self.lock:
            now=time.monotonic();s=self.snap
            d=dict(state=self.state,reason=self.reason,table=self.table,pose=s.pose,scan=s.scan,command=self.last,control_gap_ms=self.control_gap_ms,control_max_ms=self.control_max_ms,scan_age_ms=None if s.scan_at is None else (now-s.scan_at)*1000,image_age_ms=None if s.image_at is None else (now-s.image_at)*1000)
        self.status_pub.publish(String(data=json.dumps(d)));self.status_count+=1;self.t.event("status",**d)

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--scenario",choices=["normal","stop","sensor","service_timeout","duplicate","close"],default="normal")
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);t=Trace(a.out/"events.jsonl")
    rclpy.init();n=Controller(t,a.scenario);ex=MultiThreadedExecutor(num_threads=4);ex.add_node(n)
    start=time.monotonic();result={}
    try:
        while time.monotonic()-start<175:
            ex.spin_once(timeout_sec=.02)
            with n.lock:
                term=n.terminal_at;pose=n.snap.pose;state=n.state
                if term and time.monotonic()-term>2 and pose and abs(pose[3])<.015 and abs(pose[4])<.03:
                    expected={"normal":"COMPLETE","duplicate":"COMPLETE","stop":"STOPPED","sensor":"FAULT","service_timeout":"FAULT","close":"FAULT"}[a.scenario]
                    expected_reason={"sensor":"scan_stale","service_timeout":"service_timeout","close":"order_stale","stop":"operator_stop"}.get(a.scenario)
                    result=dict(state=state,reason=n.reason,pose=pose,table=n.table,pass_=state==expected and (expected_reason is None or n.reason==expected_reason))
                    break
        else:result=dict(pass_=False,error="bounded runtime timeout",state=n.state)
    except Exception as e:result=dict(pass_=False,error=repr(e),state=n.state)
    finally:
        ex.shutdown(timeout_sec=5)
        for _ in range(3):n.publish(0.,0.);time.sleep(.05)
        n.pool.shutdown(wait=True);n.destroy_node();rclpy.shutdown();t.close()
        (a.out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps(result),flush=True)
    return int(not result.get("pass_"))
if __name__=="__main__":raise SystemExit(main())
