"""Bounded P08 actual WSL2 run. Never connects to physical robots."""
import argparse,hashlib,json,os,re,signal,subprocess,sys,time
from pathlib import Path
from gazebo_demo.p07.d10_profile import make_model
from .scene import make_scene,reduce_camera_resolution,configure_lidar_rate,configure_physics_step,lightweight_visual_model
ROOT=Path(__file__).resolve().parents[2]
SCENARIOS=("normal","stop","sensor","service_timeout","duplicate","close")
def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--table",choices=("T01","T02"),default="T01")
    p.add_argument("--scenario",choices=SCENARIOS,default="normal")
    p.add_argument("--gpu-gui",action="store_true")
    p.add_argument("--lidar-hz",type=int,choices=(10,20),default=10)
    p.add_argument("--diagnostic",action="store_true")
    p.add_argument("--step-ms",type=int,choices=(1,2),default=1)
    p.add_argument("--light-visual",action="store_true")
    p.add_argument("--compact-gui",action="store_true",help="OGRE1 CPU GUI with bounded llvmpipe worker count")
    p.add_argument("--loopback-udp",action="store_true",help="Fast DDS 2.14 local UDP only; disable builtin transports for this run")
    a=p.parse_args();out=a.out.resolve()
    if a.compact_gui and a.gpu_gui:p.error("compact GUI is software-only")
    # No concurrent simulation, and no global environment modification.
    ps=subprocess.check_output(["ps","-eo","comm,args"],text=True)
    if any(re.match(r"\s*(gz|ruby|ros2)\s",l) and ("gz sim" in l or "ros2 launch" in l) for l in ps.splitlines()):raise RuntimeError("existing simulation")
    out.mkdir(parents=True,exist_ok=False)
    (out/"source_commit.txt").write_text(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True))
    paths=sorted((ROOT/"gazebo_demo/p08").glob("*.py"))+[ROOT/"gazebo_demo/p08/native_probe.cc",ROOT/"gazebo_demo/p08/compact_gui.config",ROOT/"gazebo_demo/p08/loopback_udp.xml"]+[ROOT/"gazebo_demo/p05/restaurant.sdf",ROOT/"gazebo_demo/p07/d10_profile.py",ROOT/"gazebo_demo/p07/common.py",ROOT/"gazebo_demo/p07/model.py",ROOT/"gazebo_demo/p05/model.py"]
    (out/"source.sha256").write_text("".join(hashlib.sha256(x.read_bytes()).hexdigest()+"  "+str(x.relative_to(ROOT))+"\n" for x in paths))
    src=Path("/opt/ros/jazzy/share/turtlebot3_gazebo/models/turtlebot3_waffle_pi/model.sdf")
    profile=make_model(src,out/"model.sdf",10)
    reduce_camera_resolution(out/"model.sdf")
    configure_lidar_rate(out/"model.sdf",a.lidar_hz)
    profile.update(camera_width=320,camera_height=240,lidar_hz=a.lidar_hz)
    profile.update(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),model_sha256=hashlib.sha256((out/"model.sdf").read_bytes()).hexdigest())
    make_scene(ROOT/"gazebo_demo/p05/restaurant.sdf",out/"restaurant.sdf")
    configure_physics_step(out/"restaurant.sdf",a.step_ms)
    if a.light_visual:profile["light_visual_links"]=lightweight_visual_model(out/"model.sdf",out/"restaurant.sdf")
    profile["model_sha256"]=hashlib.sha256((out/"model.sdf").read_bytes()).hexdigest()
    profile.update(step_ms=a.step_ms,world_sha256=hashlib.sha256((out/"restaurant.sdf").read_bytes()).hexdigest())
    (out/"model_profile.json").write_text(json.dumps(profile,indent=2)+"\n")
    env=os.environ.copy();env.update(ROS_DOMAIN_ID="93",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION=f"ch09_p08_{os.getpid()}",TURTLEBOT3_MODEL="waffle_pi",GZ_SIM_RESOURCE_PATH="/opt/ros/jazzy/share/turtlebot3_gazebo/models:"+env.get("GZ_SIM_RESOURCE_PATH",""),GALLIUM_DRIVER="d3d12",MESA_D3D12_DEFAULT_ADAPTER_NAME="NVIDIA",PYTHONUNBUFFERED="1")
    for k in ("ROS_LOCALHOST_ONLY","LIBGL_ALWAYS_SOFTWARE","LIBGL_ALWAYS_INDIRECT","MESA_LOADER_DRIVER_OVERRIDE"):env.pop(k,None)
    if a.loopback_udp:
        env.update(RMW_IMPLEMENTATION="rmw_fastrtps_cpp",FASTRTPS_DEFAULT_PROFILES_FILE=str(ROOT/"gazebo_demo/p08/loopback_udp.xml"),FASTDDS_DEFAULT_PROFILES_FILE=str(ROOT/"gazebo_demo/p08/loopback_udp.xml"))
        env.pop("FASTDDS_BUILTIN_TRANSPORTS",None)
    gui=env.copy()
    if not a.gpu_gui:gui.update(GALLIUM_DRIVER="llvmpipe",LIBGL_ALWAYS_SOFTWARE="1");gui.pop("MESA_D3D12_DEFAULT_ADAPTER_NAME",None)
    if a.compact_gui:gui.update(LP_NUM_THREADS="2")
    rec=dict(scenario=a.scenario,table=a.table,software_gui=not a.gpu_gui,compact_gui=a.compact_gui,loopback_udp=a.loopback_udp,exit={},captures=[])
    procs={};logs={}
    def start(name,argv,e=env):
        f=(out/(name+".log")).open("w");logs[name]=f
        procs[name]=subprocess.Popen(argv,env=e,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    def stop(name,send=True):
        if name not in procs:return
        q=procs[name];forced=False
        if send and q.poll() is None:os.killpg(q.pid,signal.SIGINT)
        try:q.wait(timeout=5)
        except subprocess.TimeoutExpired:
            forced=True;os.killpg(q.pid,signal.SIGTERM)
            try:q.wait(timeout=3)
            except subprocess.TimeoutExpired:os.killpg(q.pid,signal.SIGKILL);q.wait()
        rec["exit"][name]={"rc":q.returncode,"forced":forced};logs[name].close()
    def windows():
        r=subprocess.run(["xwininfo","-root","-tree"],capture_output=True,text=True,timeout=3)
        return dict(re.findall(r'^\s*(0x[\da-f]+)\s+"([^"]+)"',r.stdout,re.M))
    baseline=windows()
    def capture():
        # Only the new experiment's own windows, never desktop/user windows.
        for wid,title in windows().items():
            if wid in baseline:continue
            kind="gazebo" if title=="Gazebo Sim" else "order-ui" if title.startswith("CH09 P08 Serving Robot") else None
            if not kind or any(x["kind"]==kind and x.get("raw") for x in rec["captures"]):continue
            try:
                info=subprocess.check_output(["xwininfo","-id",wid],text=True,timeout=2)
                if "IsViewable" not in info:continue
                (out/(kind+"_window.txt")).write_text(info)
                subprocess.run(["xwd","-silent","-nobdrs","-id",wid,"-out",str(out/(kind+".xwd"))],check=True,timeout=3)
                rec["captures"].append(dict(kind=kind,window=wid,raw=True))
            except Exception as e:rec["captures"].append(dict(kind=kind,raw=False,error=repr(e)))
    try:
        if a.diagnostic:
            flags=subprocess.check_output(["pkg-config","--cflags","--libs","gz-transport13","gz-msgs10"],text=True).split()
            subprocess.run(["g++","-O2",str(ROOT/"gazebo_demo/p08/native_probe.cc"),"-o",str(out/"native_probe"),*flags],check=True,timeout=30)
        start("server",["gz","sim","-r","-s","-v","2",str(out/"restaurant.sdf")])
        time.sleep(2)
        gui_args=["gz","sim","-g","-v","2"]
        if a.compact_gui:gui_args+=["--render-engine-gui","ogre","--gui-config",str(ROOT/"gazebo_demo/p08/compact_gui.config")]
        start("gui",gui_args,gui)
        start("bridge",["ros2","launch",str(ROOT/"gazebo_demo/p08/spawn.launch.py"),f"model_path:={out/'model.sdf'}",f"embedded:={str(a.light_visual).lower()}"])
        if a.diagnostic:
            start("native_probe",[str(out/"native_probe"),str(out/"native.csv")])
        start("controller",[sys.executable,"-m","gazebo_demo.p08.controller",str(out/"controller"),"--scenario",a.scenario])
        start("ui",[sys.executable,"-m","gazebo_demo.p08.order_ui",str(out/"ui"),"--table",a.table,"--auto",a.scenario])
        begin=time.monotonic();last_capture=0.
        while procs["controller"].poll() is None:
            if time.monotonic()-begin>182:raise RuntimeError("controller bounded timeout")
            if any(procs[k].poll() is not None for k in ("server","gui","bridge")):raise RuntimeError("runtime simulator/bridge exited")
            if procs["ui"].poll() not in (None,0):raise RuntimeError("UI exited with error")
            if time.monotonic()-begin>12 and time.monotonic()-last_capture>8 and len(rec["captures"])<8:
                capture();last_capture=time.monotonic()
            time.sleep(.2)
        rec["controller_rc"]=procs["controller"].returncode
        rec["summary"]=json.loads((out/"controller/summary.json").read_text())
        if any(procs[k].poll() is not None for k in ("server","gui","bridge")):raise RuntimeError("simulator exited before functional end")
        if a.scenario!="close":
            try:procs["ui"].wait(timeout=4)
            except subprocess.TimeoutExpired:raise RuntimeError("UI terminal status not received")
        rec["ui_rc"]=procs["ui"].poll()
        if rec["ui_rc"]!=0:raise RuntimeError("UI did not exit normally")
    except Exception as e:rec["error"]=repr(e)
    finally:
        # On unexpected error stop the simulation before tearing down any remaining command process.
        if "error" in rec:
            try:subprocess.run(["gz","service","-s","/world/default/control","--reqtype","gz.msgs.WorldControl","--reptype","gz.msgs.Boolean","--timeout","2000","--req","pause: true"],env=env,capture_output=True,timeout=4)
            except Exception:pass
        stop("ui");stop("controller");stop("native_probe");stop("bridge")
        try:
            r=subprocess.run(["gz","service","-s","/server_control","--reqtype","gz.msgs.ServerControl","--reptype","gz.msgs.Boolean","--timeout","3000","--req","stop: true"],env=env,capture_output=True,text=True,timeout=7)
            (out/"server_control.log").write_text(r.stdout+r.stderr);rec["server_control_rc"]=r.returncode
        except Exception as e:rec["server_control_error"]=repr(e)
        stop("server",send=False);stop("gui")
        rec["pass"]=("error" not in rec and rec.get("controller_rc")==0 and rec.get("ui_rc")==0 and rec.get("summary",{}).get("pass_",False))
        (out/"receipt.json").write_text(json.dumps(rec,indent=2)+"\n")
        print(json.dumps(rec),flush=True)
    return int(not rec["pass"])
if __name__=="__main__":raise SystemExit(main())
