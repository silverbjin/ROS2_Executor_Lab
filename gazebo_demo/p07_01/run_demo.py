#!/usr/bin/env python3
"""Bounded actual Gazebo D01/D02 integration and evidence runner."""
import argparse, json, math, os, pathlib, re, signal, subprocess, sys, time
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TwistStamped
from std_msgs.msg import String
P=pathlib.Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser()
    p.add_argument("out",type=pathlib.Path)
    p.add_argument("--software",action="store_true")
    p.add_argument("--software-gui",action="store_true",help="isolated GUI fallback; preserve GPU server unless --software is set")
    p.add_argument("--stage",choices=("all","motion"),default="all",help="motion reuses independently verified graph evidence")
    args=p.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    # Refuse concurrent simulator/launch jobs before starting any nodes.
    ps=subprocess.check_output(["ps","-eo","comm,args"],text=True)
    if any(re.match(r"\s*(gz|ruby|ros2)\s",l) and ("gz sim" in l or "ros2 launch" in l) for l in ps.splitlines()):
        raise RuntimeError("existing simulation; refuse concurrent run")
    env=os.environ.copy()
    env.update(ROS_DOMAIN_ID="89",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION=f"ch09_p0701_{os.getpid()}",TURTLEBOT3_MODEL="waffle_pi",GZ_SIM_RESOURCE_PATH="/opt/ros/jazzy/share/turtlebot3_gazebo/models:"+env.get("GZ_SIM_RESOURCE_PATH",""))
    env["PYTHONUNBUFFERED"]="1"
    env.pop("ROS_LOCALHOST_ONLY",None)
    env.pop("LIBGL_ALWAYS_SOFTWARE",None)
    env["GALLIUM_DRIVER"]="llvmpipe" if args.software else "d3d12"
    if args.software:
        env["LIBGL_ALWAYS_SOFTWARE"]="1";env.pop("MESA_D3D12_DEFAULT_ADAPTER_NAME",None)
    else:env["MESA_D3D12_DEFAULT_ADAPTER_NAME"]="NVIDIA"
    os.environ.update({k:v for k,v in env.items() if k.startswith(("ROS_","GZ_"))})
    os.environ.pop("ROS_LOCALHOST_ONLY",None)
    procs={};files={};receipt={"exit":{},"checks":{},"software":args.software,"stage":args.stage}
    receipt["software_gui"]=args.software_gui
    rows=[];node=None;odom=None;last_cmd=None
    def event(e,**kw):rows.append(dict(ns=time.monotonic_ns(),event=e,**kw))
    def start(name,argv,process_env=None):
        files[name]=(out/(name+".log")).open("w")
        q=subprocess.Popen(argv,env=process_env if process_env is not None else env,cwd=P,stdout=files[name],stderr=subprocess.STDOUT,start_new_session=True)
        procs[name]=q;event("process_start",name=name,pid=q.pid)
    def stop(name,send=True):
        if name not in procs:return
        q=procs[name]
        if q.poll() is None and send:os.killpg(q.pid,signal.SIGINT)
        forced=False
        try:q.wait(timeout=5)
        except subprocess.TimeoutExpired:
            forced=True;os.killpg(q.pid,signal.SIGTERM)
            try:q.wait(timeout=3)
            except subprocess.TimeoutExpired:os.killpg(q.pid,signal.SIGKILL);q.wait()
        files[name].close();receipt["exit"][name]={"rc":q.returncode,"forced":forced,"pid":q.pid}
        event("process_exit",name=name,rc=q.returncode)
    def cli(name,argv,limit=12,expected=(0,)):
        r=subprocess.run(argv,env=env,cwd=P,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=limit)
        (out/(name+".log")).write_text(r.stdout)
        if r.returncode not in expected:raise RuntimeError(name+f" rc={r.returncode}: "+r.stdout[-300:])
        return r.stdout
    def wait(predicate,limit=12):
        end=time.monotonic()+limit
        while time.monotonic()<end:
            rclpy.spin_once(node,timeout_sec=.05)
            if predicate():return
        raise RuntimeError("wait timeout")
    def dwell(seconds):
        end=time.monotonic()+seconds
        while time.monotonic()<end:rclpy.spin_once(node,timeout_sec=.05)
    def graph():
        return sorted(n for n,ns in node.get_node_names_and_namespaces())
    def count(topic):return [node.count_publishers(topic),node.count_subscribers(topic)]
    def check(name,ok,**kw):
        receipt["checks"][name]={"pass":bool(ok),**kw}
        if not ok:raise RuntimeError("check failed: "+name)
    def on_odom(msg):
        nonlocal odom
        v=msg.twist.twist.linear.x;p=msg.pose.pose.position
        odom=(p.x,p.y,v);event("odom",x=p.x,y=p.y,v=v)
    def on_cmd(msg):
        nonlocal last_cmd
        last_cmd=msg.twist.linear.x;event("cmd",speed=last_cmd)
    def on_chatter(msg):event("chatter",data=msg.data)
    def on_order(msg):event("order_observed",data=msg.data)
    def distance(a,b):return math.hypot(b[0]-a[0],b[1]-a[1])
    def logtext(name):return (out/(name+".log")).read_text(errors="replace")
    try:
        start("server",["gz","sim","-r","-s","-v","2",str(P.parent/"p05/restaurant.sdf")])
        time.sleep(2)
        gui_env=env.copy()
        if args.software_gui:
            gui_env.update(GALLIUM_DRIVER="llvmpipe",LIBGL_ALWAYS_SOFTWARE="1")
            gui_env.pop("MESA_D3D12_DEFAULT_ADAPTER_NAME",None)
        start("gui",["gz","sim","-g","-v","2"],gui_env)
        start("bridge",["ros2","launch","turtlebot3_gazebo","spawn_turtlebot3.launch.py","x_pose:=0.0","y_pose:=0.0"])
        rclpy.init();node=Node("ch09_audit")
        subs=[node.create_subscription(Odometry,"/odom",on_odom,qos_profile_sensor_data),
              node.create_subscription(TwistStamped,"/cmd_vel",on_cmd,10),
              node.create_subscription(String,"/chatter",on_chatter,10),
              node.create_subscription(String,"/ch09/order",on_order,10)]
        wait(lambda:odom is not None and count("/cmd_vel")[1]>=2,25)
        check("initial_pose",math.hypot(*odom[:2])<.04,x=odom[0],y=odom[1])
        if args.stage=="all":
            start("talker",["ros2","run","demo_nodes_cpp","talker"])
            start("listener_cpp",["ros2","run","demo_nodes_cpp","listener"])
            wait(lambda:count("/chatter")[0]==1 and count("/chatter")[1]>=2,15)
            dwell(1.1)
            start("listener_py",["ros2","run","demo_nodes_py","listener","--ros-args","-r","__node:=listener_py"])
            wait(lambda:count("/chatter")[1]>=3,12)
            wait(lambda:"I heard" in logtext("listener_cpp") and "I heard" in logtext("listener_py"),10)
            check("cross_language", "I heard" in logtext("listener_cpp") and "I heard" in logtext("listener_py"),counts=count("/chatter"))
            # CLI creates a separate participant; readiness of audit does not prove CLI discovery.
            # Keep each attempt's output; require exact node names in a bounded retry.
            for attempt in range(1,4):
                nlist=cli(f"nodes_attempt_{attempt}",["ros2","node","list","--no-daemon","--spin-time","5"],limit=15)
                tlist=cli(f"topics_attempt_{attempt}",["ros2","topic","list","-t","--no-daemon","--spin-time","5"],limit=15)
                graph_ok=set(("/talker","/listener","/listener_py")).issubset(nlist.splitlines()) and "/chatter" in tlist and "/cmd_vel" in tlist
                if graph_ok:break
            (out/"nodes.log").write_text(nlist)
            (out/"topics.log").write_text(tlist)
            check("cli_graph",graph_ok,attempts=attempt)
            cli("chatter_info",["ros2","topic","info","/chatter","-v"])
            cli("chatter_echo",["ros2","topic","echo","/chatter","--once"])
            # hz is a streaming tool; use a bounded process, preserve stdout after SIGINT.
            for hz_attempt in range(1,3):
                hz_name=f"chatter_hz_attempt_{hz_attempt}"
                start(hz_name,["ros2","topic","hz","/chatter","--wall-time","--spin-time","5","--window","2"])
                try:
                    deadline=time.monotonic()+18
                    while time.monotonic()<deadline:
                        rclpy.spin_once(node,timeout_sec=.05)
                        if "average rate" in logtext(hz_name) or procs[hz_name].poll() is not None:break
                finally:
                    stop(hz_name)
                hz_text=logtext(hz_name)
                if "average rate" in hz_text:break
            (out/"chatter_hz.log").write_text(hz_text)
            check("chatter_hz","average rate" in hz_text,attempts=hz_attempt)
            start("rqt_graph",["ros2","run","rqt_graph","rqt_graph"])
            dwell(3)
            check("rqt_process_alive",procs["rqt_graph"].poll() is None)
            # D02 original loose coupling exercises.
            stop("listener_py")
            wait(lambda:count("/chatter")[1]==2,12)
            before=sum(r["event"]=="chatter" for r in rows);dwell(2)
            check("subscriber_remove",sum(r["event"]=="chatter" for r in rows)>before and procs["talker"].poll() is None and procs["listener_cpp"].poll() is None,counts=count("/chatter"))
            stop("talker")
            wait(lambda:count("/chatter")[0]==0,12)
            before=sum(r["event"]=="chatter" for r in rows);dwell(2)
            check("publisher_remove",sum(r["event"]=="chatter" for r in rows)==before and procs["listener_cpp"].poll() is None and "listener" in graph(),counts=count("/chatter"),nodes=graph())
            stop("listener_cpp")
        check("pre_motion_simulator_alive",all(procs[k].poll() is None for k in ("server","gui","bridge")))
        # D01 bounded real CLI velocity; no other command publisher.
        check("d01_exclusive_command",count("/cmd_vel")[0]==0,counts=count("/cmd_vel"))
        cli("cmd_type",["ros2","topic","info","/cmd_vel","-v"])
        start_pose=odom
        move=["ros2","topic","pub","-r","10","-t","15","-w","2","--max-wait-time-secs","8","--keep-alive","0.5","/cmd_vel","geometry_msgs/msg/TwistStamped","{header: auto, twist: {linear: {x: 0.08}}}"]
        start("d01_move",move)
        wait(lambda:procs["d01_move"].poll() is not None,15)
        stop("d01_move")
        start("d01_zero",["ros2","topic","pub","-r","10","-t","5","-w","2","--max-wait-time-secs","8","--keep-alive","0.5","/cmd_vel","geometry_msgs/msg/TwistStamped","{header: auto, twist: {linear: {x: 0.0}}}"])
        wait(lambda:procs["d01_zero"].poll() is not None,15);stop("d01_zero");wait(lambda:last_cmd==0 and abs(odom[2])<.015,3);dwell(.4)
        d1=distance(start_pose,odom)
        check("d01_motion",.02<d1<.5 and abs(odom[2])<.015 and last_cmd==0 and receipt["exit"]["d01_move"]["rc"]==0 and receipt["exit"]["d01_zero"]["rc"]==0,displacement_m=d1,start=start_pose,end=odom)
        wait(lambda:count("/cmd_vel")[0]==0,10)
        # D02 application graph: separate OS processes and one motion publisher.
        start("controller",[sys.executable,str(P/"nodes.py"),"controller"])
        wait(lambda:"ch09_controller" in graph() and count("/cmd_vel")[0]==1,12)
        dwell(.5)
        check("d02_initial_zero",last_cmd==0)
        start_pose=odom
        start("order",[sys.executable,str(P/"nodes.py"),"order"])
        wait(lambda:count("/ch09/order")[0]==1 and last_cmd==.08,12)
        start("monitor",[sys.executable,str(P/"nodes.py"),"monitor"])
        wait(lambda:count("/ch09/order")[1]>=3,12)
        dwell(.6)
        check("d02_monitor_join","monitor_received" in logtext("monitor"),counts=count("/ch09/order"))
        stop("monitor")
        wait(lambda:count("/ch09/order")[1]==2,12)
        check("d02_monitor_leave",procs["controller"].poll() is None and procs["order"].poll() is None and last_cmd==.08,counts=count("/ch09/order"))
        stop("order")
        t=time.monotonic_ns();wait(lambda:last_cmd==0,5);zero=(time.monotonic_ns()-t)/1e6
        dwell(.8)
        d2=distance(start_pose,odom)
        check("d02_order_loss",.02<d2<.5 and abs(odom[2])<.015 and last_cmd==0 and procs["controller"].poll() is None,displacement_m=d2,after_exit_zero_ms=zero,start=start_pose,end=odom,nodes=graph())
        check("total_motion_bound",math.hypot(*odom[:2])<.8,x=odom[0],y=odom[1])
        stop("controller");stop("rqt_graph")
        check("functional_end_simulator_alive",all(procs[k].poll() is None for k in ("server","gui","bridge")))
    except Exception as exc:receipt["error"]=repr(exc)
    finally:
        for name in ("order","monitor","controller","d01_move","d01_zero","chatter_hz","talker","listener_cpp","listener_py","rqt_graph","bridge"):
            if name in procs and name not in receipt["exit"]:stop(name)
        try:cli("server_control",["gz","service","-s","/server_control","--reqtype","gz.msgs.ServerControl","--reptype","gz.msgs.Boolean","--timeout","3000","--req","stop: true"],8)
        except Exception as exc:receipt["server_control_error"]=repr(exc)
        stop("server",send=False);stop("gui")
        if node is not None:node.destroy_node();rclpy.shutdown()
        (out/"events.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
        (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
        print(json.dumps(receipt),flush=True)
    return int("error" in receipt)
if __name__=="__main__":sys.exit(main())
