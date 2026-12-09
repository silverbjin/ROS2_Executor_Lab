#!/usr/bin/env python3
"""Sequential ROS 2 experiment runner. Starts and stops only its own child processes."""
import argparse, subprocess, sys, os, signal, uuid
from pathlib import Path
from check_matrix import PLANS, label

ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/'demo/executor_visual_demo.py'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--study',choices=['basic','spin','threads','groups','work','process','application'],default='basic')
    p.add_argument('--repeat',type=int,default=3); p.add_argument('--delay',type=float,default=3.0)
    p.add_argument('--output',default='results/matrix.csv'); p.add_argument('--periodic',action='store_true')
    a=p.parse_args()
    if not 1<=a.repeat<=30 or not .5<=a.delay<=8: p.error('invalid bounds')
    path=Path(a.output).resolve(); path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): p.error('output already exists; use a new name to preserve evidence')
    env=os.environ.copy(); env['ROS_AUTOMATIC_DISCOVERY_RANGE']='LOCALHOST'
    failed=False
    for i,(mode,n,work,loop) in enumerate(PLANS[a.study]):
        prefix='/executor_lesson_'+uuid.uuid4().hex[:12]
        base=[sys.executable,str(DEMO)]
        with path.with_suffix(f'.{i:02d}.{mode}.log').open('w') as log:
            worker=subprocess.Popen(base+['worker','--prefix',prefix,'--mode',mode,'--threads',str(n),'--work',work,'--delay',str(a.delay),'--loop-delay',str(loop)]+(['--periodic'] if a.periodic or a.study=='application' else []),env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                repeat=1 if mode=='no_spin' else a.repeat
                rc=subprocess.run(base+['probe','--prefix',prefix,'--repeat',str(repeat),'--output',str(path),'--label',label(mode,n,work,loop,float(a.delay))],env=env,timeout=20+17*repeat).returncode
                expected=2 if mode=='no_spin' else 0
                if rc!=expected: failed=True; print(f'Unexpected exit {rc}: {mode}',file=sys.stderr)
            except subprocess.TimeoutExpired: failed=True; print(f'Probe process timeout: {mode}',file=sys.stderr)
            finally:
                if worker.poll() is None:
                    worker.send_signal(signal.SIGINT)
                    try: worker.wait(timeout=12)
                    except subprocess.TimeoutExpired:
                        os.killpg(worker.pid,signal.SIGKILL); worker.wait(); failed=True
                if worker.returncode != 0:
                    failed=True; print(f'Worker exit {worker.returncode}: {mode}',file=sys.stderr)
    return int(failed)
if __name__=='__main__': raise SystemExit(main())
