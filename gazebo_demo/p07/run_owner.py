"""Owner actual Gazebo integration runner, bounded and isolated, simulation only."""
import argparse,json,os,pathlib,re,signal,subprocess,sys,time,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
GROUPS={
 "sensor":["d03"],
 "stationary":["d04","d05-direct","d05-worker","d06-single","d06-short","d07-default","d07-split","d07-reentrant","d08-race","d08-lock","d09-blocking","d09-async","d09-external"],
 "integration":["d10"]
}
def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);p.add_argument("--group",choices=["all",*GROUPS],default="all")
    p.add_argument("--stages",nargs="+",choices=[s for seq in GROUPS.values() for s in seq],help="run only selected stages, preserving successful evidence")
    p.add_argument("--software-gui",action="store_true",help="isolated GUI renderer fallback; server remains GPU")
    p.add_argument("--d10-camera-hz",type=int,choices=[5,10,30],default=30,help="D10 only; isolated model copy, unchanged installed model")
    a=p.parse_args()
    ps=subprocess.check_output(["ps","-eo","comm,args"],text=True)
    if any(re.match(r"\s*(gz|ruby|ros2)\s",l) and ("gz sim" in l or "ros2 launch" in l) for l in ps.splitlines()):
        raise RuntimeError("existing simulator/launch: refuse concurrent run")
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False)
    (out/"source_commit.txt").write_text(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True))
    paths=sorted((ROOT/"gazebo_demo/p07").glob("*.py"))+[ROOT/"gazebo_demo/p05/restaurant.sdf",ROOT/"gazebo_demo/p05/model.py"]
    (out/"source.sha256").write_text("".join(hashlib.sha256(x.read_bytes()).hexdigest()+"  "+str(x.relative_to(ROOT))+"\n" for x in paths))
    result={}
    for group,stages in GROUPS.items():
        if a.group not in ("all",group):continue
        stages=[s for s in stages if a.stages is None or s in a.stages]
        if not stages:continue
        env=os.environ.copy()
        env.update(ROS_DOMAIN_ID="92",ROS_AUTOMATIC_DISCOVERY_RANGE="LOCALHOST",GZ_PARTITION=f"ch09_p07_{os.getpid()}_{group}",TURTLEBOT3_MODEL="waffle_pi",GZ_SIM_RESOURCE_PATH="/opt/ros/jazzy/share/turtlebot3_gazebo/models:"+env.get("GZ_SIM_RESOURCE_PATH",""),GALLIUM_DRIVER="d3d12",MESA_D3D12_DEFAULT_ADAPTER_NAME="NVIDIA",PYTHONUNBUFFERED="1")
        env.pop("ROS_LOCALHOST_ONLY",None);env.pop("LIBGL_ALWAYS_SOFTWARE",None)
        g=out/group;g.mkdir();procs={};files={};rec={"stages":{},"exit":{},"software_gui":a.software_gui}
        def start(name,argv,process_env=None):
            f=(g/(name+".log")).open("w");files[name]=f
            procs[name]=subprocess.Popen(argv,cwd=ROOT,env=process_env if process_env is not None else env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
        def stop(name,send=True):
            if name not in procs:return
            q=procs[name];forced=False
            if send and q.poll() is None:os.killpg(q.pid,signal.SIGINT)
            try:q.wait(timeout=6)
            except subprocess.TimeoutExpired:
                forced=True;os.killpg(q.pid,signal.SIGTERM)
                try:q.wait(timeout=3)
                except subprocess.TimeoutExpired:os.killpg(q.pid,signal.SIGKILL);q.wait()
            rec["exit"][name]={"rc":q.returncode,"forced":forced};files[name].close()
        try:
            start("server",["gz","sim","-r","-s","-v","2",str(ROOT/"gazebo_demo/p05/restaurant.sdf")])
            time.sleep(2)
            gui_env=env.copy()
            if a.software_gui:
                gui_env.update(GALLIUM_DRIVER="llvmpipe",LIBGL_ALWAYS_SOFTWARE="1")
                gui_env.pop("MESA_D3D12_DEFAULT_ADAPTER_NAME",None)
            start("gui",["gz","sim","-g","-v","2"],gui_env)
            if group=="integration" and a.d10_camera_hz!=30:
                from .d10_profile import make_model
                source=pathlib.Path("/opt/ros/jazzy/share/turtlebot3_gazebo/models/turtlebot3_waffle_pi/model.sdf")
                model=g/"model.sdf"
                profile=make_model(source,model,a.d10_camera_hz)
                profile.update(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),model_sha256=hashlib.sha256(model.read_bytes()).hexdigest())
                (g/"model_profile.json").write_text(json.dumps(profile,indent=2)+"\n")
                start("bridge",["ros2","launch",str(ROOT/"gazebo_demo/p07/d10_spawn.launch.py"),f"model_path:={model}"])
            else:
                start("bridge",["ros2","launch","turtlebot3_gazebo","spawn_turtlebot3.launch.py","x_pose:=0.0","y_pose:=0.0"])
            for stage in stages:
                f=(g/(stage+".log")).open("w")
                with f:
                    q=subprocess.Popen([sys.executable,"-m","gazebo_demo.p07.stages",stage,str(g/stage)],cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
                    try:q.wait(timeout=55)
                    except subprocess.TimeoutExpired:
                        os.killpg(q.pid,signal.SIGTERM)
                        try:q.wait(timeout=3)
                        except subprocess.TimeoutExpired:os.killpg(q.pid,signal.SIGKILL);q.wait()
                summary=g/stage/"summary.json"
                rec["stages"][stage]={"rc":q.returncode,"summary":json.loads(summary.read_text()) if summary.exists() else None}
                print(group,stage,rec["stages"][stage],flush=True)
                # Stationary stages never command motion, so independent failures do not block later stages.
                if q.returncode and group!="stationary":break
                if any(procs[k].poll() is not None for k in ("server","gui","bridge")):raise RuntimeError("simulator process exited unexpectedly")
        except Exception as e:rec["error"]=repr(e)
        finally:
            stop("bridge")
            try:
                r=subprocess.run(["gz","service","-s","/server_control","--reqtype","gz.msgs.ServerControl","--reptype","gz.msgs.Boolean","--timeout","3000","--req","stop: true"],env=env,capture_output=True,text=True,timeout=7)
                (g/"server_control.log").write_text(r.stdout+r.stderr);rec["server_control_rc"]=r.returncode
            except Exception as e:rec["server_control_error"]=repr(e)
            stop("server",send=False);stop("gui")
            (g/"receipt.json").write_text(json.dumps(rec,indent=2)+"\n")
            result[group]=rec
    (out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    passed=bool(result) and all("error" not in r and all(x["rc"]==0 for x in r["stages"].values()) and len(r["stages"])==len([s for s in GROUPS[g] if a.stages is None or s in a.stages]) for g,r in result.items())
    print("FUNCTIONAL",passed,flush=True)
    return int(not passed)
if __name__=="__main__":sys.exit(main())
