"""EX02-07: extend the Subscriber, never publish motor commands."""
import argparse
import json
import threading
import time
from collections import deque
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor, MultiThreadedExecutor
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from std_msgs.msg import String
from .metrics import summarize

MODES = ('timer', 'single', 'short', 'worker', 'default', 'split', 'reentrant', 'student')

class MinimalSubscriber(Node):
    def __init__(self, mode, delay, period):
        super().__init__('ch09_r02_observer')
        self.mode, self.delay = mode, delay
        self.lock = threading.Lock()
        self.events = deque(maxlen=20000)
        self.seq = 0
        self.pending = None
        self.result = None
        self.coalesced = 0
        self.wake = threading.Event()
        self.stop = threading.Event()
        self.worker = None
        self.sensor_group = self.default_callback_group
        self.control_group = self.default_callback_group
        if mode == 'split':
            self.sensor_group = MutuallyExclusiveCallbackGroup()
            self.control_group = MutuallyExclusiveCallbackGroup()
        elif mode == 'reentrant':
            self.sensor_group = ReentrantCallbackGroup()
            self.control_group = MutuallyExclusiveCallbackGroup()
        elif mode == 'student':
            from .student_task import groups
            self.sensor_group, self.control_group = groups(self)
        self.sub = self.create_subscription(
            String, '/ch09_r02/topic', self.listener_callback, 10,
            callback_group=self.sensor_group)
        self.timer = self.create_timer(period, self.control_callback,
                                       callback_group=self.control_group)
        if mode == 'worker':
            self.worker = threading.Thread(target=self.worker_loop, name='perception')
            self.worker.start()

    def event(self, name, i=-1):
        with self.lock:
            self.events.append((name, time.perf_counter_ns(), i, threading.get_ident()))

    def listener_callback(self, msg):
        with self.lock:
            i = self.seq
            self.seq += 1
        self.event('sensor_start', i)
        if self.mode == 'worker':
            with self.lock:
                if self.pending is not None:
                    self.coalesced += 1
                self.pending = (i, msg.data, time.perf_counter_ns())
            self.wake.set()
        else:
            if self.mode not in ('timer', 'short'):
                time.sleep(self.delay)
        self.event('sensor_end', i)

    def worker_loop(self):
        while not self.stop.is_set():
            self.wake.wait(0.1)
            self.wake.clear()
            with self.lock:
                request = self.pending
                self.pending = None
            if request is None or self.stop.is_set():
                continue
            i, data, received_ns = request
            self.event('worker_start', i)
            if self.stop.wait(self.delay):
                break
            with self.lock:
                self.result = (data, received_ns, time.perf_counter_ns())
            self.event('worker_end', i)

    def control_callback(self):
        self.event('control_start')
        if self.mode == 'worker':
            with self.lock:
                snapshot = self.result
            fresh = snapshot is not None and time.perf_counter_ns()-snapshot[1] <= 350_000_000
            self.event('fresh' if fresh else 'stale')
        # No Twist publisher, no physical control.
        self.event('control_end')

    def finish(self):
        self.stop.set()
        self.wake.set()
        if self.worker is not None:
            self.worker.join()
        with self.lock:
            events = list(self.events)
            coalesced = self.coalesced
        return events, coalesced

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=MODES, default='timer')
    p.add_argument('--delay', type=float, default=.08)
    p.add_argument('--control-period', type=float, default=.02)
    p.add_argument('--seconds', type=float, default=5)
    p.add_argument('--out', default='events.jsonl')
    a = p.parse_args()
    if not (0 <= a.delay <= .5 and .01 <= a.control_period <= .5 and 2 <= a.seconds <= 20):
        p.error('delay 0..0.5, control-period .01..0.5, seconds 2..20')
    rclpy.init()
    node = None
    executor = None
    try:
        node = MinimalSubscriber(a.mode, a.delay, a.control_period)
        executor = (MultiThreadedExecutor(num_threads=4)
                    if a.mode in ('default','split','reentrant','student')
                    else SingleThreadedExecutor())
        executor.add_node(node)
        # Discovery is asynchronous; exclude discovery time from observation.
        discovery_deadline = time.monotonic()+5
        while rclpy.ok() and node.count_publishers('/ch09_r02/topic') == 0 and time.monotonic() < discovery_deadline:
            time.sleep(.05)
        if node.count_publishers('/ch09_r02/topic') == 0:
            raise SystemExit('NO_EVIDENCE: publisher discovery timeout')
        until = time.monotonic()+a.seconds
        while rclpy.ok() and time.monotonic() < until:
            executor.spin_once(timeout_sec=.05)
        executor.shutdown()
        executor = None
        events, coalesced = node.finish()
        path = Path(a.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', encoding='utf-8') as f:
            for name,t,i,tid in events:
                f.write(json.dumps(dict(event=name, t_ns=t, id=i, thread=tid))+'\n')
        summary = dict(mode=a.mode, delay_s=a.delay, control_period_s=a.control_period,
                       worker_coalesced=coalesced, **summarize(events))
        path.with_suffix('.summary.json').write_text(json.dumps(summary, indent=2)+'\n')
        print(json.dumps(summary))
        if summary['sensor_completed']==0 or summary['control_count']<2:
            raise SystemExit('NO_EVIDENCE: check publisher/domain')
    finally:
        if executor is not None:
            executor.shutdown()
        if node is not None:
            node.finish()
            node.destroy_node()
        rclpy.try_shutdown()
