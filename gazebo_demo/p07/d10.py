"""D10 lightweight integration: order, asynchronous service, real image and straight waypoint."""
import time
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan,Image
from std_msgs.msg import String
from std_srvs.srv import Trigger
from .common import *
from .model import safe_speed,mean_sample,SCAN_TTL,ODOM_TTL
from .d09 import Kitchen,SERVICE

class Order(Node):
    def __init__(self):
        super().__init__("ch09_order")
        self.pub=self.create_publisher(String,"/ch09/order",10)
        self.timer=self.create_timer(.2,lambda:self.pub.publish(String(data="T01")))
class Serve(Node):
    def __init__(self,t,a):
        super().__init__("ch09_serve")
        self.t=t;self.a=a;self.scan=None;self.order_at=None;self.image_at=None;self.future=None
        self.start=None;self.state="WAIT_ORDER";self.last=0.;self.enabled=False
        self.pub=self.create_publisher(TwistStamped,"/cmd_vel",10)
        self.status_pub=self.create_publisher(String,"/ch09/status",10)
        self.client=self.create_client(Trigger,SERVICE)
        self.sub=self.create_subscription(String,"/ch09/order",self.on_order,10)
        self.scan_sub=self.create_subscription(LaserScan,"/scan",self.on_scan,qos_profile_sensor_data)
        self.image_sub=self.create_subscription(Image,"/camera/image_raw",self.on_image,qos_profile_sensor_data)
        self.timer=self.create_timer(.02,self.control)
        self.status_timer=self.create_timer(.2,self.status)
    def on_order(self,m):
        if m.data=="T01":
            self.order_at=time.monotonic();self.t.event("order_rx",at=self.order_at)
    def on_scan(self,m):
        d=front_distance(m.ranges,m.angle_min,m.angle_increment,m.range_min,m.range_max)
        self.scan=None if d is None else (d,time.monotonic())
        self.t.event("scan_rx",distance=d,at=None if self.scan is None else self.scan[1],stamp=m.header.stamp.sec+m.header.stamp.nanosec/1e9)
    def on_image(self,m):
        if m.data:
            avg=mean_sample(m.data)
            self.image_at=time.monotonic()
            self.t.event("image",encoding=m.encoding,width=m.width,height=m.height,sample_mean=avg)
    def transition(self,s):
        if s!=self.state:self.state=s;self.t.event("state",state=s)
    def fault(self,reason,now):
        self.t.event("fault",reason=reason,now=now,scan_age=None if self.scan is None else now-self.scan[1],scan_distance=None if self.scan is None else self.scan[0],odom_age=now-self.a.odom_at,order_age=None if self.order_at is None else now-self.order_at,image_age=None if self.image_at is None else now-self.image_at,move_age=now-getattr(self,"started_at",now),sim_clock=self.a.clock)
        self.transition("FAULT")
    def status(self):
        self.status_pub.publish(String(data=self.state));self.t.event("status",state=self.state)
    def control(self):
        now=time.monotonic();speed=0.
        if self.enabled:
            if self.state=="WAIT_ORDER" and self.order_at is not None and now-self.order_at<.6 and self.client.service_is_ready():
                self.future=self.client.call_async(Trigger.Request());self.transition("WAIT_KITCHEN")
            if self.state=="WAIT_KITCHEN" and self.future.done():
                if self.future.result().success and self.image_at is not None and now-self.image_at<1.:
                    self.start=self.a.pose;self.started_at=now;self.transition("MOVE")
                elif not self.future.result().success:self.fault("kitchen_rejected",now)
            if self.state=="MOVE":
                if self.a.pose is not None and distance(self.start,self.a.pose)>=.15:self.transition("ARRIVED")
                elif now-self.started_at>7 or self.order_at is None or now-self.order_at>.6 or self.image_at is None or now-self.image_at>1.:
                    reason="move_timeout" if now-self.started_at>7 else "order_stale" if self.order_at is None or now-self.order_at>.6 else "image_stale"
                    self.fault(reason,now)
                else:
                    speed=safe_speed(now,self.scan,self.a.odom_at,limit=.95)
                    if speed==0.:
                        reason="scan_missing" if self.scan is None else "scan_stale" if not 0<=now-self.scan[1]<=SCAN_TTL else "odom_stale" if not 0<=now-self.a.odom_at<=ODOM_TTL else "obstacle" if self.scan[0]<=.95 else "invalid_guard_input"
                        self.fault(reason,now)
        send(self,self.pub,speed);self.last=speed;self.t.event("control",speed=speed,state=self.state)

def d10(t):
    ex=SingleThreadedExecutor();a=Audit(t);n=Serve(t,a);o=Order();k=Kitchen(t)
    status=[]
    sub=a.create_subscription(String,"/ch09/status",lambda m:status.append(m.data),10)
    for x in (a,n,o,k):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a)
        wait(ex,lambda:n.scan is not None and n.image_at is not None and n.order_at is not None and n.client.service_is_ready() and n.pub.get_subscription_count()==1,20)
        p=a.pose;n.enabled=True
        wait(ex,lambda:n.state in ("ARRIVED","FAULT"),12)
        stationary(ex,a);spin_for(ex,.5)
        require(n.state=="ARRIVED" and "ARRIVED" in status,"arrival/status not observed")
        d=distance(p,a.pose);require(.15<=d<.25 and n.last==0.,"waypoint bound")
        return dict(state=n.state,displacement_m=d,final_v=a.pose[2],image_count=sum(r["event"]=="image" for r in t.rows),
                    server_calls=sum(r["event"]=="server_received" for r in t.rows),status_received=len(status),last_scan=n.scan[0])
    finally:
        n.enabled=False;send(n,n.pub,0.);spin_for(ex,.3);destroy(ex,n,a,o,k)
