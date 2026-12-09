#!/usr/bin/env python3
"""Actual Tk GUI / ROS 2 worker smoke under Xvfb, not WSLg acceptance."""
import argparse, os, signal, subprocess, sys, uuid
from pathlib import Path
from check_matrix import label
ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/'demo/executor_visual_demo.py'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);a=p.parse_args()
    path=Path(a.output).resolve();path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): p.error('output exists')
    for mode in ('single','default','split'):
        prefix='/executor_gui_'+uuid.uuid4().hex[:12]
        base=[sys.executable,str(DEMO)];env=os.environ.copy();env['ROS_AUTOMATIC_DISCOVERY_RANGE']='LOCALHOST'
        with path.with_suffix(f'.{mode}.worker.log').open('w') as wlog, path.with_suffix(f'.{mode}.gui.log').open('w') as glog:
            worker=subprocess.Popen(base+['worker','--mode',mode,'--prefix',prefix],env=env,stdout=wlog,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                subprocess.run(base+['ui','--gui-smoke','--prefix',prefix,'--output',str(path),'--label',label(mode,2,'wait',.5,3.0)],env=env,stdout=glog,stderr=subprocess.STDOUT,timeout=35,check=True)
            finally:
                if worker.poll() is None: worker.send_signal(signal.SIGINT)
                try: worker.wait(timeout=12)
                except subprocess.TimeoutExpired: os.killpg(worker.pid,signal.SIGKILL);worker.wait();raise
            if worker.returncode: raise RuntimeError(f'worker exit {worker.returncode}')
    return 0
if __name__=='__main__': raise SystemExit(main())
