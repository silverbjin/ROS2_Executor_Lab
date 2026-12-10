#!/usr/bin/env python3
"""P05: simulation only. Never connect this experiment to a physical robot."""
import argparse
import json
import math
from pathlib import Path
import statistics
import threading
import time

import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor, MultiThreadedExecutor, ExternalShutdownException
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TwistStamped
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from rosgraph_msgs.msg import Clock
from std_msgs.msg import Empty

from model import front_distance, StopLatch, intervals_ms

TOPIC = '/ch09/p05/'
VISION_RANGE = 1.10
STOP_RANGE = 1.02
WORK_S = 2.0

class Trace:
    def __init__(self):
        self.lock=threading.Lock()
        self.rows=[]
    def add(self,event,**fields):
        with self.lock:
            self.rows.append(dict(ns=time.monotonic_ns(),tid=threading.get_native_id(),event=event,**fields))
    def snapshot(self):
        with self.lock:
            return list(self.rows)
    def first(self,event):
        return next((r for r in self.snapshot() if r['event']==event),None)
    def save(self,path):
        path.write_text(''.join(json.dumps(r)+'\n' for r in self.snapshot()),encoding='utf-8')

class Controller(Node):
    def __init__(self,mode,trace):
        super().__init__('ch09_controller')
        self.trace=trace
        self.latch=StopLatch()
        self.control_group=self.default_callback_group
        self.vision_group=(MutuallyExclusiveCallbackGroup()
                           if mode=='split' else self.default_callback_group)
        self.pub=self.create_publisher(TwistStamped,'/cmd_vel',10)
        self.start_sub=self.create_subscription(Empty,TOPIC+'start',self.on_start,10,callback_group=self.control_group)
        self.stop_sub=self.create_subscription(Empty,TOPIC+'stop',self.on_stop,10,callback_group=self.control_group)
        self.vision_sub=self.create_subscription(Empty,TOPIC+'vision',self.on_vision,10,callback_group=self.vision_group)
        self.timer=self.create_timer(.020,self.on_control,callback_group=self.control_group)
        self.end_at=0.0
    def publish(self,speed):
        msg=TwistStamped()
        msg.header.stamp=self.get_clock().now().to_msg()
        msg.twist.linear.x=speed
        self.pub.publish(msg)
    def on_start(self,_):
        self.latch.start()
        self.end_at=time.monotonic()+9.0
        self.trace.add('motion_start')
    def on_control(self):
        if self.latch.running and time.monotonic()>=self.end_at:
            self.latch.stop()
            self.trace.add('controller_timeout')
        speed=self.latch.speed()
        self.publish(speed)
        if self.latch.running:
            self.trace.add('control',speed=speed)
    def on_stop(self,_):
        self.trace.add('stop_callback')
        self.latch.stop()
        self.publish(0.0)
        self.trace.add('stop_zero')
    def on_vision(self,_):
        self.trace.add('vision_start')
        time.sleep(WORK_S)
        self.trace.add('vision_end')

class Observer(Node):
    def __init__(self,trace):
        super().__init__('ch09_observer')
        self.trace=trace
        self.start_pub=self.create_publisher(Empty,TOPIC+'start',10)
        self.vision_pub=self.create_publisher(Empty,TOPIC+'vision',10)
        self.stop_pub=self.create_publisher(Empty,TOPIC+'stop',10)
        self.scan_sub=self.create_subscription(LaserScan,'/scan',self.on_scan,qos_profile_sensor_data)
        self.odom_sub=self.create_subscription(Odometry,'/odom',self.on_odom,qos_profile_sensor_data)
        self.clock_sub=self.create_subscription(Clock,'/clock',self.on_clock,qos_profile_sensor_data)
        self.scan=None
        self.odom=None
        self.clock=None
        self.clock_base=None
        self.started=False
        self.vision_sent=False
        self.stop_sent=False
        self.settle_since=None
        self.settled=False
    def on_clock(self,msg):
        self.clock=msg.clock.sec+msg.clock.nanosec*1e-9
    def on_odom(self,msg):
        p=msg.pose.pose.position
        v=msg.twist.twist.linear.x
        self.odom=dict(x=p.x,y=p.y,v=v,odom_ns=time.monotonic_ns())
        if self.started:
            self.trace.add('odom',**self.odom)
        ack=self.trace.first('stop_zero') if self.stop_sent else None
        if ack is not None:
            if abs(v)<.015:
                if self.settle_since is None:
                    self.settle_since=time.monotonic()
                if not self.settled and time.monotonic()-self.settle_since>=.35:
                    self.trace.add('settled',**self.odom)
                    self.settled=True
            else:
                self.settle_since=None
    def on_scan(self,msg):
        d=front_distance(msg.ranges,msg.angle_min,msg.angle_increment,msg.range_min,msg.range_max)
        if d is None:
            self.scan=None
            return
        self.scan=dict(distance=d,scan_ns=time.monotonic_ns())
        if not self.started or self.odom is None:
            return
        self.trace.add('scan',distance=d)
        if not self.vision_sent and d<=VISION_RANGE:
            self.vision_sent=True
            self.trace.add('vision_request',distance=d,**self.odom)
            self.vision_pub.publish(Empty())
        if not self.stop_sent and d<=STOP_RANGE:
            self.stop_sent=True
            self.trace.add('stop_request',distance=d,**self.odom)
            self.stop_pub.publish(Empty())
    def ready(self):
        now=time.monotonic_ns()
        return (self.odom is not None and self.scan is not None and self.clock is not None
                and now-self.odom['odom_ns']<500_000_000
                and now-self.scan['scan_ns']<500_000_000
                and all(p.get_subscription_count()>0 for p in
                        (self.start_pub,self.vision_pub,self.stop_pub)))

def summarize(rows,mode):
    def first(event):
        return next(r for r in rows if r['event']==event)
    a=first('start_request')
    b=first('stop_request')
    c=first('stop_zero')
    d=first('settled')
    v1=first('vision_start')
    v2=first('vision_end')
    control=[r['ns'] for r in rows if r['event']=='control' and r['ns']<=c['ns']]
    gaps=intervals_ms(control)
    overlap=sum(v1['ns']<x<v2['ns'] for x in control)
    if not (v1['ns']<b['ns']<v2['ns']):
        raise RuntimeError('STOP not issued during active vision work')
    if not (a['ns']<b['ns']<=c['ns']<=d['ns']):
        raise RuntimeError('invalid event order')
    if not gaps or abs(d['v'])>=.015:
        raise RuntimeError('insufficient control/settling evidence')
    if any(r['event']=='controller_timeout' for r in rows):
        raise RuntimeError('controller timeout')
    if b['ns']-b['odom_ns']>250_000_000:
        raise RuntimeError('stale odometry at STOP')
    if mode=='split' and not overlap:
        raise RuntimeError('no control execution during vision')
    if mode!='split' and overlap:
        raise RuntimeError('unexpected overlap')
    return dict(mode=mode,start_x=a['x'],start_y=a['y'],start_range=a['distance'],
                stop_x=b['x'],stop_range=b['distance'],final_x=d['x'],final_y=d['y'],
                stop_to_zero_ms=(c['ns']-b['ns'])/1e6,
                stop_to_settled_ms=(d['ns']-b['ns'])/1e6,
                post_request_travel_m=math.hypot(d['x']-b['x'],d['y']-b['y']),
                odom_age_ms=(b['ns']-b['odom_ns'])/1e6,
                max_control_gap_ms=max(gaps),median_control_gap_ms=statistics.median(gaps),
                control_during_vision=overlap,control_count=len(control),
                vision_ms=(v2['ns']-v1['ns'])/1e6)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=('single','default','split'),required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    trace=Trace()
    rclpy.init()
    ctrl=Controller(args.mode,trace)
    obs=Observer(trace)
    ex=SingleThreadedExecutor() if args.mode=='single' else MultiThreadedExecutor(num_threads=4)
    oe=SingleThreadedExecutor()
    ex.add_node(ctrl)
    oe.add_node(obs)
    errors=[]
    def run():
        try:
            ex.spin()
        except ExternalShutdownException:
            pass
        except Exception as exc:
            errors.append(repr(exc))
    th=threading.Thread(target=run)
    th.start()
    result=None
    try:
        deadline=time.monotonic()+24
        while not (obs.ready() and ctrl.pub.get_subscription_count()>0):
            if time.monotonic()>deadline or errors:
                raise RuntimeError('startup readiness timeout')
            oe.spin_once(timeout_sec=.1)
        if abs(obs.odom['x'])>.04 or abs(obs.odom['y'])>.04 or obs.scan['distance']<=VISION_RANGE:
            raise RuntimeError('unexpected initial pose or scan distance')
        sim_start=obs.clock
        wall_start=time.monotonic()
        obs.started=True
        trace.add('start_request',distance=obs.scan['distance'],**obs.odom)
        obs.start_pub.publish(Empty())
        deadline=time.monotonic()+13
        while not (obs.settled and trace.first('vision_end')):
            if time.monotonic()>deadline or errors:
                raise RuntimeError('trial did not finish')
            oe.spin_once(timeout_sec=.05)
        result=summarize(trace.snapshot(),args.mode)
        result['rtf_observed']=(obs.clock-sim_start)/(time.monotonic()-wall_start)
    finally:
        obs.stop_pub.publish(Empty())
        # Allow STOP/zero delivery before shutting down; never use shared objects after destroy.
        end=time.monotonic()+.25
        while time.monotonic()<end:
            oe.spin_once(timeout_sec=.02)
        ok=ex.shutdown(timeout_sec=5)
        th.join(timeout=5)
        oe.shutdown()
        trace.save(args.out/'events.jsonl')
        if not ok or th.is_alive():
            raise RuntimeError('executor shutdown incomplete')
        ctrl.destroy_node()
        obs.destroy_node()
        rclpy.shutdown()
    if errors:
        raise RuntimeError(str(errors))
    (args.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

if __name__=='__main__': main()
