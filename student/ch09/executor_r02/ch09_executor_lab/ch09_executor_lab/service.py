"""EX10-12: AddTwoInts, external wait / bounded blocking / async."""
import argparse
import threading
import time
import rclpy
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from example_interfaces.srv import AddTwoInts
NAME='/ch09_r02/add_two_ints'

def server_main():
    rclpy.init()
    node=Node('ch09_r02_server')
    def handle(req,res):
        res.sum=req.a+req.b
        print('server_return',res.sum,flush=True)
        return res
    srv=node.create_service(AddTwoInts,NAME,handle)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

def client_main():
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=['external','blocking','async'],default='external')
    a=p.parse_args()
    rclpy.init()
    node=Node('ch09_r02_client')
    cli=node.create_client(AddTwoInts,NAME)
    ex=MultiThreadedExecutor(num_threads=4)
    ex.add_node(node)
    done=threading.Event()
    result=[]
    req=AddTwoInts.Request(a=2,b=3)
    def report(f):
        try:
            result.append(f.result().sum)
            print('future_done',result[-1],flush=True)
        finally:
            done.set()
    try:
        if not cli.wait_for_service(timeout_sec=5):
            raise SystemExit('server unavailable')
        if a.mode=='external':
            f=cli.call_async(req)
            ex.spin_until_future_complete(f,timeout_sec=5)
            if not f.done() or f.cancelled():
                raise SystemExit('future timeout/cancelled')
            report(f)
        else:
            def on_timer():
                timer.cancel()  # exactly one request
                f=cli.call_async(req)
                f.add_done_callback(report)
                print('request_sent',flush=True)
                if a.mode=='blocking':
                    ok=done.wait(.6)
                    print('blocking_wait_end',ok,flush=True)
                print('callback_return',flush=True)
            timer=node.create_timer(.05,on_timer)
            until=time.monotonic()+5
            while rclpy.ok() and not done.is_set() and time.monotonic()<until:
                ex.spin_once(timeout_sec=.05)
        if result != [5]:
            raise SystemExit('NO_EVIDENCE or wrong result')
    finally:
        ex.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()
