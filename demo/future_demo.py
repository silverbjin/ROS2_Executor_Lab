#!/usr/bin/env python3
"""Isolated service/Future example. Client waits outside any callback."""
import argparse
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor, ExternalShutdownException
from std_srvs.srv import Trigger
import time

def main():
    p=argparse.ArgumentParser();p.add_argument('role',choices=['server','client']);a=p.parse_args()
    rclpy.init(args=[]);node=Node('future_'+a.role);ex=SingleThreadedExecutor();ex.add_node(node)
    try:
        if a.role=='server':
            def handler(req,res):
                time.sleep(1);res.success=True;res.message='AI task complete';return res
            srv=node.create_service(Trigger,'/executor_lesson/future',handler)
            ex.spin()
        else:
            cli=node.create_client(Trigger,'/executor_lesson/future')
            if not cli.wait_for_service(timeout_sec=5): raise RuntimeError('service unavailable')
            timer=node.create_timer(.2,lambda: node.get_logger().info('Other callback still running'))
            future=cli.call_async(Trigger.Request());ex.spin_until_future_complete(future,timeout_sec=5)
            if not future.done(): raise TimeoutError('future not complete')
            result=future.result()
            if result is None or not result.success: raise RuntimeError("service failed")
            print(result)
    except (KeyboardInterrupt, ExternalShutdownException): pass
    finally:
        ex.shutdown();node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()
if __name__=='__main__': main()
