"""One endpoint per process; stdin reader queues commands, executor owns ROS APIs."""
import argparse
import ctypes as C
import importlib.util
import json
import os
import queue
import sys
import threading
import time
from collections import deque
from pathlib import Path
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import (QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy,
                       LivelinessPolicy, qos_profile_sensor_data)
from rclpy.event_handler import PublisherEventCallbacks, SubscriptionEventCallbacks
from .payload import encode, decode, msg_type
from .trace import Trace, guard

def policy_module(directory):
    path = Path(directory).resolve(strict=True) / 'policy_choices.py'
    if not path.is_file() or path.is_symlink():
        raise ValueError('policy file missing or symlink')
    spec = importlib.util.spec_from_file_location('local_ch13_policy', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def qos_dict(q):
    return {**{k: getattr(q, k).name for k in ('reliability', 'durability', 'history', 'liveliness')},
            'depth': q.depth, 'deadline_ns': q.deadline.nanoseconds,
            'lifespan_ns': q.lifespan.nanoseconds,
            'lease_ns': q.liveliness_lease_duration.nanoseconds,
            'avoid_ros_namespace_conventions': q.avoid_ros_namespace_conventions}

# Jazzy linux/amd64 ABI: rmw/types.h and rmw/time.h. RMW graph discovery
# does not communicate history/depth; obtain the live local RCL entity profile.
class RmwTime(C.Structure):
    _fields_ = [('sec', C.c_uint64), ('nsec', C.c_uint64)]

class RmwQos(C.Structure):
    _fields_ = [('history', C.c_int), ('depth', C.c_size_t),
                ('reliability', C.c_int), ('durability', C.c_int),
                ('deadline', RmwTime), ('lifespan', RmwTime),
                ('liveliness', C.c_int), ('lease', RmwTime),
                ('avoid', C.c_bool)]

def actual_qos(endpoint, role):
    # Fail closed on unsupported layout; keep the entity alive during the C call.
    if C.sizeof(RmwQos) != 88 or RmwQos.depth.offset != 8 or RmwQos.lease.offset != 64:
        raise RuntimeError('unsupported Jazzy rmw_qos_profile_t ABI')
    lib = C.CDLL('librcl.so')
    name = 'rcl_publisher_get_actual_qos' if role == 'publisher' else 'rcl_subscription_get_actual_qos'
    fn = getattr(lib, name)
    fn.argtypes = [C.c_void_p]
    fn.restype = C.POINTER(RmwQos)
    with endpoint.handle:
        ptr = fn(endpoint.handle.pointer)
        if not ptr:
            raise RuntimeError('RCL actual QoS unavailable')
        q = ptr.contents
        def ns(v): return v.sec * 1_000_000_000 + v.nsec
        return dict(history=HistoryPolicy(q.history).name, depth=q.depth,
                    reliability=ReliabilityPolicy(q.reliability).name,
                    durability=DurabilityPolicy(q.durability).name,
                    deadline_ns=ns(q.deadline), lifespan_ns=ns(q.lifespan),
                    liveliness=LivelinessPolicy(q.liveliness).name, lease_ns=ns(q.lease),
                    avoid_ros_namespace_conventions=bool(q.avoid))

def make_qos(a):
    if a.profile == 'sensor':
        return qos_profile_sensor_data
    if a.profile == 'default10':
        return 10                  # original integer QoS API, not a reconstructed profile
    rel, dur = a.rel, a.dur
    if a.selection:
        m = policy_module(a.policy_dir)
        context = {'case': a.case, 'task': a.selection}
        if a.selection == 'reliability' and a.actor == 'subscriber':
            rel = m.reliability_request(a.offer_rel, context)
        elif a.selection == 'durability':
            dur = (m.durability_offer(context) if a.actor == 'publisher'
                   else m.durability_request(a.offer_dur, context))
    if rel not in ('R', 'BE') or dur not in ('TL', 'V'):
        raise ValueError('policy choice invalid or incomplete')
    return QoSProfile(history=HistoryPolicy.KEEP_LAST, depth=a.depth,
                      reliability=ReliabilityPolicy.RELIABLE if rel == 'R' else ReliabilityPolicy.BEST_EFFORT,
                      durability=DurabilityPolicy.TRANSIENT_LOCAL if dur == 'TL' else DurabilityPolicy.VOLATILE,
                      liveliness=LivelinessPolicy.AUTOMATIC)

def parser():
    p = argparse.ArgumentParser()
    for k in ('run','case','namespace','uuid','trace','actor'):
        p.add_argument('--'+k, required=True)
    p.add_argument('--epoch', type=int, required=True)
    p.add_argument('--kind', choices=('seq','scan'), required=True)
    p.add_argument('--rel', choices=('R','BE'), default='R')
    p.add_argument('--dur', choices=('TL','V'), default='V')
    p.add_argument('--depth', type=int, choices=(5,10), default=5)
    p.add_argument('--profile', choices=('explicit','sensor','default10'), default='explicit')
    p.add_argument('--policy-dir')
    p.add_argument('--selection', choices=('reliability','durability'))
    p.add_argument('--offer-rel', choices=('R','BE'), default='R')
    p.add_argument('--offer-dur', choices=('TL','V'), default='V')
    return p

class Controlled(Node):
    def __init__(self, a, trace):
        self.a, self.trace = a, trace
        self.topic = a.namespace + '/' + a.kind
        guard(a.namespace, a.actor, self.topic)
        super().__init__(a.actor, namespace=a.namespace, use_global_arguments=False, enable_rosout=False,
                         start_parameter_services=False, enable_logger_service=False)
        if self.get_fully_qualified_name() != a.namespace+'/'+a.actor:
            raise RuntimeError('unexpected remap')
        self.inbox = queue.Queue()
        self.stopping = False
        self.timer = self.create_timer(0.02, self.poll)
        self.heartbeat = self.create_timer(0.2, self.pulse)
        self.pending = deque()
        self.sent = set()
        self.active = None
        self.next_ns = 0
        self.last_pulse = time.monotonic_ns()

    def start_input(self):
        def read():
            try:
                for line in sys.stdin:
                    self.inbox.put(json.loads(line))
            except Exception as exc:
                self.inbox.put({'op':'ERROR','id':'stdin','reason':str(exc)})
            finally:
                self.inbox.put({'op':'EOF','id':'stdin'})
        threading.Thread(target=read, daemon=True).start()
        self.trace.emit('process_ready')

    def reply(self, c, **fields):
        self.trace.emit('ack', command_id=c['id'], op=c['op'], **fields)

    def poll(self):
        if self.pending and time.monotonic_ns() >= self.next_ns:
            seq = self.pending.popleft()
            self.publish_sample(seq)
            self.sent.add(seq)
            self.next_ns = time.monotonic_ns() + 200_000_000
            if not self.pending:
                self.reply(self.active, completed=True)
                self.active = None
        try:
            c = self.inbox.get_nowait()
        except queue.Empty:
            return
        self.trace.emit('command_received', **c)
        self.handle_command(c)

    def handle_command(self, c):
        op = c['op']
        if op in ('STOP','EOF'):
            if self.pending:
                raise RuntimeError('stop during unfinished SEND')
            self.reply(c)
            self.stopping = True
        elif op == 'SNAPSHOT':
            self.reply(c, snapshot=self.snapshot())
        elif op in ('SEND','SEND_HISTORY','SEND_NEW') and self.a.actor == 'publisher':
            ids = c['ids']
            if self.pending or not ids or len(ids)>10 or len(set(ids))!=len(ids) or self.sent.intersection(ids):
                raise ValueError('duplicate or overlapping SEND')
            self.pending.extend(ids)
            self.active = c
            self.next_ns = time.monotonic_ns()
        else:
            raise ValueError('unexpected command '+op)

    def pulse(self):
        now = time.monotonic_ns()
        self.trace.emit('heartbeat', timer_gap_ns=now-self.last_pulse)
        self.last_pulse = now

    def snapshot(self):
        return {}

class Endpoint(Controlled):
    def on_match(self, event):
        self.trace.emit('matched', current_count=event.current_count, source='event')

    def on_incompatible(self, event):
        self.trace.emit('incompatible_qos', policy=int(event.last_policy_kind),
                        count=event.total_count, supported=True)

    def snapshot(self):
        n = self.endpoint.get_subscription_count() if self.a.actor == 'publisher' else self.endpoint.get_publisher_count()
        self.trace.emit('matched', current_count=n, source='endpoint_count')
        return {'count': n}

    def pulse(self):
        super().pulse()
        self.snapshot()

class DemoPublisher(Endpoint):
    def __init__(self, a, trace):
        super().__init__(a, trace)
        q = make_qos(a)
        try:
            self.endpoint = self.create_publisher(msg_type(a.kind), self.topic, q,
                event_callbacks=PublisherEventCallbacks(matched=self.on_match, incompatible_qos=self.on_incompatible))
        except Exception as exc:
            trace.emit('endpoint_error', reason=str(exc))
            raise             # never fall back to graph count or different RMW
        trace.emit('endpoint_created', topic=self.topic, requested=q if isinstance(q,int) else qos_dict(q),
                   actual=actual_qos(self.endpoint, a.actor), actual_source='rcl_get_actual_qos')

    def publish_sample(self, seq):
        msg = encode(self.a.kind, seq)
        self.trace.emit('publish_before', seq=seq)
        try:
            self.endpoint.publish(msg)
        except Exception as exc:
            self.trace.emit('publish_error', seq=seq, reason=str(exc))
            raise
        self.trace.emit('publish_after', seq=seq)

class DemoSubscriber(Endpoint):
    def __init__(self, a, trace):
        super().__init__(a, trace)
        q = make_qos(a)
        try:
            self.endpoint = self.create_subscription(msg_type(a.kind), self.topic, self.on_sample, q,
                event_callbacks=SubscriptionEventCallbacks(matched=self.on_match, incompatible_qos=self.on_incompatible))
        except Exception as exc:
            trace.emit('endpoint_error', reason=str(exc))
            raise
        trace.emit('endpoint_created', topic=self.topic, requested=q if isinstance(q,int) else qos_dict(q),
                   actual=actual_qos(self.endpoint, a.actor), actual_source='rcl_get_actual_qos')

    def on_sample(self, msg):
        seq = decode(self.a.kind, msg)
        self.trace.emit('callback_entry', seq=seq)
        self.trace.emit('callback_end', seq=seq)

def serve(a, cls):
    # Direct entry-point invocation must not bypass the domain/discovery safety guard.
    domain=os.environ.get('ROS_DOMAIN_ID','')
    if (not domain.isdecimal() or not 0<=int(domain)<=101 or
        os.environ.get('ROS_DISTRO')!='jazzy' or
        os.environ.get('ROS_AUTOMATIC_DISCOVERY_RANGE')!='LOCALHOST' or
        os.environ.get('RMW_IMPLEMENTATION')!='rmw_fastrtps_cpp' or
        any(os.environ.get(k) for k in ('ROS_STATIC_PEERS','ROS_DISCOVERY_SERVER','ROS_LOCALHOST_ONLY',
            'FASTRTPS_DEFAULT_PROFILES_FILE','FASTDDS_DEFAULT_PROFILES_FILE','RMW_FASTRTPS_USE_QOS_FROM_XML',
            'ROS_SECURITY_ENABLE','ROS_SECURITY_KEYSTORE','ROS_SECURITY_STRATEGY','CYCLONEDDS_URI',
            'FASTDDS_BUILTIN_TRANSPORTS','RMW_FASTRTPS_PUBLICATION_MODE'))):
        raise RuntimeError('HOLD: explicit isolated Jazzy domain and RMW required')
    trace = Trace(a.trace,a.run,a.case,a.epoch,a.actor,a.uuid)
    trace.emit('process_start')
    node = executor = None
    rc = 1
    try:
        rclpy.init(args=[])
        node = cls(a, trace)
        executor = SingleThreadedExecutor()
        executor.add_node(node)
        node.start_input()
        while rclpy.ok() and not node.stopping:
            executor.spin_once(timeout_sec=0.1)
        rc = 0 if node.stopping else 1
    except NotImplementedError as exc:
        trace.emit('exercise_incomplete', reason=str(exc))
        rc = 3
    except BaseException as exc:
        trace.emit('error', reason=repr(exc))
    finally:
        try:
            if executor:
                executor.shutdown(timeout_sec=1.0)
            if node:
                node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()
        except BaseException as exc:
            trace.emit('error', reason=repr(exc))
            rc = 1
        trace.emit('process_exit', rc=rc)
        trace.close()
    return rc

def main():
    a = parser().parse_args()
    return serve(a, {'publisher':DemoPublisher,'subscriber':DemoSubscriber}[a.actor])

if __name__ == '__main__':
    sys.exit(main())
