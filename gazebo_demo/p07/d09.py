"""D09: real ROS service response and bounded same-group blocking demonstration."""
import threading,time
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor,MultiThreadedExecutor
from std_srvs.srv import Trigger
from .common import *

SERVICE="/ch09/kitchen_ready"

class Kitchen(Node):
    def __init__(self,t):
        super().__init__("ch09_kitchen");self.t=t
        self.srv=self.create_service(Trigger,SERVICE,self.on_request)
    def on_request(self,request,response):
        self.t.event("server_received");response.success=True;response.message="ready"
        self.t.event("server_return");return response

class Client(Node):
    def __init__(self,t,mode):
        super().__init__("ch09_client");self.t=t;self.mode=mode
        self.client=self.create_client(Trigger,SERVICE)
        self.future=None;self.done=threading.Event();self.returned=False;self.timed_out=False
        self.timer=self.create_timer(.1,self.request);self.timer.cancel()
    def complete(self,future):
        self.t.event("future_done",success=future.result().success)
        self.done.set()
    def request(self):
        self.timer.cancel()
        self.t.event("callback_start")
        self.future=self.client.call_async(Trigger.Request())
        self.future.add_done_callback(self.complete)
        if self.mode=="blocking":
            self.timed_out=not self.done.wait(.6)
            self.t.event("blocking_wait_end",timeout=self.timed_out)
        self.t.event("callback_return");self.returned=True

def d09(t,mode):
    sx=SingleThreadedExecutor();k=Kitchen(t);sx.add_node(k)
    th=threading.Thread(target=sx.spin,daemon=True);th.start()
    ex=MultiThreadedExecutor(num_threads=4);a=Audit(t);n=Client(t,mode)
    for x in (a,n):ex.add_node(x)
    try:
        ready(ex,a);stationary(ex,a)
        wait(ex,lambda:n.client.service_is_ready())
        if mode=="external":
            t.event("external_request");n.future=n.client.call_async(Trigger.Request())
            ex.spin_until_future_complete(n.future,timeout_sec=4.)
            require(n.future.done() and n.future.result().success,"external future not complete")
            t.event("external_done")
        else:
            n.timer.reset()
            wait(ex,lambda:n.returned and n.done.is_set(),5)
            require(n.future.result().success,"service failure")
            if mode=="blocking":require(n.timed_out,"same-group blocking timeout not observed")
            else:require(not n.timed_out,"unexpected async timeout")
        return dict(mode=mode,success=True,blocking_timeout=n.timed_out,
                    server_calls=sum(r["event"]=="server_received" for r in t.rows))
    finally:
        destroy(ex,n,a);sx.shutdown(timeout_sec=5);th.join(5);k.destroy_node()
