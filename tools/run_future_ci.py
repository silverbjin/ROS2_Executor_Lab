#!/usr/bin/env python3
"""Verify actual service reply and timer execution during future wait."""
import os, subprocess, sys, signal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DEMO=ROOT/'demo/future_demo.py'
path=Path(sys.argv[1]);path.mkdir(parents=True,exist_ok=True)
with (path/'future_server.log').open('w') as serverlog:
    server=subprocess.Popen([sys.executable,str(DEMO),'server'],stdout=serverlog,stderr=subprocess.STDOUT,start_new_session=True)
    try:
        result=subprocess.run([sys.executable,str(DEMO),'client'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=20)
        (path/'future_client.log').write_text(result.stdout,encoding='utf-8')
        print(result.stdout)
        if result.returncode or 'AI task complete' not in result.stdout or 'Other callback still running' not in result.stdout: raise RuntimeError('future or timer evidence missing')
    finally:
        if server.poll() is None: server.send_signal(signal.SIGINT)
        try: server.wait(timeout=10)
        except subprocess.TimeoutExpired: os.killpg(server.pid,signal.SIGKILL);server.wait();raise
    if server.returncode: raise RuntimeError(f'server exit {server.returncode}')
