#!/usr/bin/env python3
"""Owner-only QA capture of the demo Tk window (not desktop). No runtime edits.
Run inside an unchanged R02 checkout on WSLg. Captures after smoke CSV write.
"""
import argparse, csv, gzip, os, pathlib, runpy, signal, struct, subprocess, sys, time, uuid

def png_from_xwd(src, dest):
    from PIL import Image
    raw=src.read_bytes()
    h=struct.unpack(">25I",raw[:100])
    size,version,fmt,depth,w,height,offset,order,_,_,_,bpp,stride,visual,r,g,b,_,_,colors,*_=h
    if not (version==7 and fmt==2 and bpp in (24,32) and depth==24 and offset==0 and (r,g,b)==(0xff0000,0xff00,0xff) and 0<w<=2000 and 0<height<=2000):
        raise ValueError("Unsupported XWD pixel layout: "+str(h))
    layout=("BGRX" if bpp==32 else "BGR") if order==0 else ("XRGB" if bpp==32 else "RGB")
    start=size+12*colors
    pixels=raw[start:start+stride*height]
    if len(pixels)!=stride*height: raise ValueError("truncated XWD")
    im=Image.frombytes("RGB",(w,height),pixels,"raw",layout,stride,1)
    if max(im.getextrema()[i][1]-im.getextrema()[i][0] for i in range(3))<30: raise ValueError("blank capture")
    im.save(dest,optimize=True)

def child(demo, png, csv_path):
    import tkinter as tk
    original=tk.Tk.destroy
    captured=False
    def capture(root):
        nonlocal captured
        if not captured and csv_path.exists():
            with csv_path.open(newline="",encoding="utf-8") as stream: rows=list(csv.DictReader(stream))
            if rows and rows[-1]["result"]=="ACK":
                captured=True
                root.update_idletasks()
                time.sleep(.12)
                xwd=png.with_suffix(".xwd")
                subprocess.run(["xwd","-silent","-nobdrs","-id",str(root.winfo_id()),"-out",str(xwd)],check=True,timeout=8)
                png_from_xwd(xwd,png)
                xwd.unlink()
                print("WINDOW_CAPTURE",png.name,flush=True)
        return original(root)
    tk.Tk.destroy=capture
    sys.path.insert(0,str(demo.parent))
    runpy.run_path(str(demo),run_name="__main__")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=pathlib.Path,required=True)
    p.add_argument("--output",type=pathlib.Path,required=True)
    a=p.parse_args()
    demo=a.source.resolve()/"demo/executor_visual_demo.py"
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if (out/"capture.csv").exists(): p.error("capture already exists")
    env=os.environ.copy();env["ROS_AUTOMATIC_DISCOVERY_RANGE"]="LOCALHOST"
    for mode in ("single","default","split"):
        prefix="/executor_capture_"+uuid.uuid4().hex[:12]
        with (out/f"{mode}.worker.log").open("w") as f:
            worker=subprocess.Popen([sys.executable,str(demo),"worker","--mode",mode,"--prefix",prefix],env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                subprocess.run([sys.executable,str(pathlib.Path(__file__).resolve()),"_child",str(demo),str(out/f"{mode}.png"),str(out/"capture.csv"),"ui","--gui-smoke","--prefix",prefix,"--output",str(out/"capture.csv"),"--label",f"{mode}/threads=2/work=wait/loop=0.5/delay=3.0"],env=env,check=True,timeout=35)
            finally:
                if worker.poll() is None: worker.send_signal(signal.SIGINT)
                try: worker.wait(timeout=12)
                except subprocess.TimeoutExpired: os.killpg(worker.pid,signal.SIGKILL);worker.wait();raise
            if worker.returncode: raise RuntimeError("worker failed")
        if not (out/f"{mode}.png").is_file(): raise RuntimeError("capture absent")
    subprocess.run([sys.executable,str(a.source/"tools/check_matrix.py"),str(out/"capture.csv"),"--study","basic","--repeat","1"],check=True)
    print("CAPTURE_PASS")
if __name__=="__main__":
    if sys.argv[1:2]==["_child"]:
        demo,png,csv_path=map(pathlib.Path,sys.argv[2:5])
        sys.argv=[str(demo)]+sys.argv[5:]
        child(demo,png,csv_path)
    else:
        main()
