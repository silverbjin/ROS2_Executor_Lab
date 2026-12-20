"""lifecycle 매니저 모사 (Nav2 lifecycle_manager 패턴, Nav2 미설치).

기동: 순서대로 configure -> 순서대로 activate.
실패: 이미 전이한 노드를 역순으로 되돌려 부분 기동을 남기지 않는다.
"""
import argparse, sys
import rclpy
from rclpy.node import Node
from lifecycle_msgs.srv import ChangeState, GetState
from lifecycle_msgs.msg import Transition
from ch15_adv_lifecycle.rules import check_order, classify_states

TRANSITIONS = {"configure": Transition.TRANSITION_CONFIGURE,
               "cleanup": Transition.TRANSITION_CLEANUP,
               "activate": Transition.TRANSITION_ACTIVATE,
               "deactivate": Transition.TRANSITION_DEACTIVATE}

class Manager(Node):
    def __init__(self, nodes):
        super().__init__("lifecycle_manager")
        self.nodes = nodes
        self.change = {n: self.create_client(ChangeState, f"/{n}/change_state")
                       for n in nodes}
        self.get = {n: self.create_client(GetState, f"/{n}/get_state")
                    for n in nodes}
    def wait_all(self, timeout=15.0):
        return all(self.change[n].wait_for_service(timeout_sec=timeout)
                   for n in self.nodes)
    def call_change(self, name, transition):
        req = ChangeState.Request()
        req.transition.id = TRANSITIONS[transition]
        fut = self.change[name].call_async(req)
        rclpy.spin_until_future_complete(self, fut, timeout_sec=10.0)
        ok = fut.done() and fut.result() is not None and fut.result().success
        print(f"TRANSITION node={name} transition={transition} ok={str(ok).lower()}",
              flush=True)
        return bool(ok)
    def state(self, name):
        fut = self.get[name].call_async(GetState.Request())
        rclpy.spin_until_future_complete(self, fut, timeout_sec=10.0)
        if fut.done() and fut.result() is not None:
            return fut.result().current_state.label
        return "unknown"
    def states(self):
        return {n: self.state(n) for n in self.nodes}
    def rollback(self, configured, activated):
        rolled = []
        for n in reversed(activated):
            if self.call_change(n, "deactivate"):
                rolled.append(n)
        for n in reversed(configured):
            self.call_change(n, "cleanup")
        return rolled
    def bringup(self):
        configured, activated = [], []
        for n in self.nodes:
            if not self.call_change(n, "configure"):
                rolled = self.rollback(configured, activated)
                st = self.states()
                print(f"RESULT mode=bringup ok=false failed={n} "
                      f"rolled_back={','.join(configured) or 'none'} "
                      f"states={st} verdict={classify_states(st)}", flush=True)
                return False
            configured.append(n)
        for n in self.nodes:
            if not self.call_change(n, "activate"):
                self.rollback(configured, activated)
                st = self.states()
                print(f"RESULT mode=bringup ok=false failed={n} "
                      f"rolled_back={','.join(configured)} states={st} "
                      f"verdict={classify_states(st)}", flush=True)
                return False
            activated.append(n)
        st = self.states()
        print(f"RESULT mode=bringup ok=true order={','.join(self.nodes)} "
              f"states={st} verdict={classify_states(st)}", flush=True)
        return classify_states(st) == "ALL_ACTIVE"
    def shutdown(self):
        ok = True
        for n in reversed(self.nodes):
            if self.state(n) == "active":
                ok = self.call_change(n, "deactivate") and ok
        for n in reversed(self.nodes):
            if self.state(n) == "inactive":
                ok = self.call_change(n, "cleanup") and ok
        st = self.states()
        print(f"RESULT mode=shutdown ok={str(ok).lower()} states={st} "
              f"verdict={classify_states(st)}", flush=True)
        return ok

def main(args=None):
    p = argparse.ArgumentParser()
    p.add_argument("--nodes", default="sensor,perception,planner,controller")
    p.add_argument("--mode", choices=["bringup", "shutdown"], default="bringup")
    a, ros_args = p.parse_known_args(args)
    nodes = [n.strip() for n in a.nodes.split(",") if n.strip()]
    violations = check_order(nodes)
    print(f"ORDER_CHECK nodes={a.nodes} violations={len(violations)} {violations}",
          flush=True)
    rclpy.init(args=ros_args)
    mgr = Manager(nodes)
    try:
        if not mgr.wait_all():
            print("RESULT ok=false reason=service_unavailable", flush=True)
            return 2
        ok = mgr.bringup() if a.mode == "bringup" else mgr.shutdown()
        return 0 if ok else 2
    finally:
        mgr.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    sys.exit(main())
