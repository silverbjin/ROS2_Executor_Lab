#!/usr/bin/env python3
"""ROS 2 Jazzy virtual robot lab. No hardware or /cmd_vel connections."""
import argparse
import csv
import json
import time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
from threading import Lock
from core import Trial

# Heavy work is top-level so spawn can import it without creating ROS nodes.
def heavy_work(delay, work):
    cpu_start = time.thread_time()
    if work == 'wait':
        time.sleep(delay)
    else:
        end = time.monotonic() + delay
        while time.monotonic() < end:
            sum(i*i for i in range(10000))
    return (time.thread_time()-cpu_start)*1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['worker','ui','probe'])
    parser.add_argument('--mode', choices=['single','default','split','single_split','reentrant','offload','no_spin','once'], default='single')
    parser.add_argument('--threads', type=int, default=2)
    parser.add_argument('--delay', type=float, default=3)
    parser.add_argument('--work', choices=['wait','cpu'], default='wait')
    parser.add_argument('--loop-delay', type=float, default=.5)
    parser.add_argument('--periodic', action='store_true')
    parser.add_argument('--repeat', type=int, default=1)
    parser.add_argument('--timeout', type=float, default=15)
    parser.add_argument('--output', default='results/trials.csv')
    parser.add_argument('--label', default='')
    parser.add_argument('--prefix', default='/executor_lesson')
    parser.add_argument('--gui-smoke', action='store_true', help='automatically invoke the GUI RUN button once, then exit on a recorded result')
    args = parser.parse_args()
    if not (0.5 <= args.delay <= 8 and 1 <= args.threads <= 16 and 0 <= args.loop_delay <= 2 and 1 <= args.repeat <= 100 and 10 <= args.timeout <= 60):
        parser.error('invalid experiment bounds')
    if not args.prefix.startswith('/') or args.prefix.endswith('/'):
        parser.error('prefix must be an absolute ROS namespace without trailing slash')
    if args.gui_smoke and args.role!='ui': parser.error('--gui-smoke requires ui role')
    import rclpy
    from rclpy.node import Node
    from rclpy.executors import SingleThreadedExecutor, MultiThreadedExecutor, ExternalShutdownException
    from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
    from std_msgs.msg import String
    topic = lambda name: args.prefix + '/' + name
    def send(pub, data): pub.publish(String(data=json.dumps(data)))

    class Robot(Node):
        def __init__(self):
            super().__init__('lesson_robot')
            self.mode = args.mode
            self.lock = Lock()
            self.pending = None
            self.pool = None
            self.status = self.create_publisher(String, topic('status'), 10)
            default = self.default_callback_group
            if self.mode in ('split','single_split','offload'):
                self.ai_group = MutuallyExclusiveCallbackGroup()
                self.stop_group = MutuallyExclusiveCallbackGroup()
                self.periodic_group = MutuallyExclusiveCallbackGroup()
            elif self.mode == 'reentrant':
                self.ai_group = self.stop_group = self.periodic_group = ReentrantCallbackGroup()
            else:
                self.ai_group = self.stop_group = self.periodic_group = default
            self.ai_sub = self.create_subscription(String, topic('ai'), self.ai, 10, callback_group=self.ai_group)
            self.stop_sub = self.create_subscription(String, topic('stop'), self.stop, 10, callback_group=self.stop_group)
            if self.mode == 'offload':
                self.pool = ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context('spawn'))
                # Same exclusive group as AI submission: pending state not raced.
                self.poll = self.create_timer(.02, self.poll_result, callback_group=self.ai_group)
            if args.periodic:
                self.last = {}
                # Separate groups for each timer in reentrant case are not required;
                # protect the shared timing state with a short lock.
                self.control = self.create_timer(.05, lambda: self.periodic('control'), callback_group=self.periodic_group)
                self.sensor = self.create_timer(.1, lambda: self.periodic('sensor'), callback_group=self.periodic_group)
        def emit(self, trial, event, **extra):
            send(self.status, dict(trial=trial, event=event, mode=self.mode, work=args.work,
                 delay=args.delay, threads=effective_threads(), **extra))
        def ai(self, msg):
            trial = json.loads(msg.data)['trial']
            if self.pool and self.pending is not None:
                self.emit(trial,'error',reason='one in-flight AI job allowed'); return
            cpu_start = time.process_time()
            self.emit(trial,'busy')
            if self.pool:
                try: self.pending = (trial, self.pool.submit(heavy_work, args.delay, args.work), cpu_start)
                except Exception as exc: self.emit(trial,'error',reason=str(exc))
            else:
                ai_cpu = heavy_work(args.delay, args.work)
                self.emit(trial,'done',worker_cpu_ms=(time.process_time()-cpu_start)*1000,ai_cpu_ms=ai_cpu)
        def poll_result(self):
            if self.pending is None: return
            trial, future, cpu_start = self.pending
            if not future.done(): return
            self.pending = None
            try: ai_cpu = future.result()
            except Exception as exc: self.emit(trial,'error',reason=str(exc)); return
            self.emit(trial,'done',worker_cpu_ms=(time.process_time()-cpu_start)*1000,ai_cpu_ms=ai_cpu)
        def stop(self, msg):
            entered = time.monotonic()
            trial = json.loads(msg.data)['trial']
            self.emit(trial,'ack',entered=entered)
        def periodic(self, kind):
            with self.lock:
                now = time.monotonic()
                before = self.last.get(kind)
                self.last[kind] = now
            if before is not None:
                send(self.status,dict(event='periodic',kind=kind,interval_ms=(now-before)*1000))

    def effective_threads():
        return 1 if args.mode in ('single','single_split','no_spin','once','offload') else args.threads

    class Observer(Node):
        def __init__(self):
            super().__init__('lesson_observer')
            self.ai = self.create_publisher(String, topic('ai'),10)
            self.stop = self.create_publisher(String, topic('stop'),10)
            self.sub = self.create_subscription(String,topic('status'),self.receive,100)
            self.trial = None
            self.recorded = False
        def receive(self,msg):
            if self.trial: self.trial.receive(json.loads(msg.data),time.monotonic())
        def ready(self):
            return (self.ai.get_subscription_count()==1 and self.stop.get_subscription_count()==1 and self.count_publishers(topic('status'))==1)
        def start(self):
            if (self.trial is not None and not self.recorded) or not self.ready(): return False
            self.trial = Trial(time.monotonic(),args.timeout)
            if args.label: self.trial.mode=args.label
            self.recorded = False
            send(self.ai,dict(trial=self.trial.trial))
            return True
        def step(self):
            t=self.trial; now=time.monotonic()
            if t is None: return
            if t.stop_due(now):
                t.requested=time.monotonic()
                send(self.stop,dict(trial=t.trial))
            if t.finished(now) and not self.recorded:
                row=t.row(now)
                row['condition']=args.label or t.mode
                path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('a',newline='',encoding='utf-8') as f:
                    w=csv.DictWriter(f,fieldnames=list(row))
                    if f.tell()==0: w.writeheader()
                    w.writerow(row)
                print(json.dumps(row),flush=True)
                self.recorded=True

    def run_ui(node, ex):
        import tkinter as tk
        root=tk.Tk(); root.title('ROS 2 Executor | Virtual STOP'); root.geometry('940x510')
        root.configure(bg='#eef2f6')
        tk.Label(root,text='AI WORK  /  STOP RESPONSE',font=('Sans',24,'bold'),bg='#eef2f6',fg='#142c43').pack(pady=12)
        info=tk.StringVar(value='Waiting for worker'); metric=tk.StringVar(value='STOP → ACK: --')
        tk.Label(root,textvariable=info,font=('Sans',13),bg='#eef2f6').pack()
        canvas=tk.Canvas(root,width=840,height=190,bg='white',highlightthickness=0); canvas.pack(pady=14)
        canvas.create_line(30,145,810,145,fill='#94a3b8',width=3)
        canvas.create_rectangle(500,30,510,158,fill='#fca5a5',outline=''); canvas.create_text(505,19,text='Virtual boundary',fill='#991b1b')
        body=canvas.create_rectangle(50,85,120,135,fill='#2563eb',outline='')
        wheels=[canvas.create_oval(x,127,x+18,145,fill='#1e293b') for x in (59,94)]
        tk.Label(root,textvariable=metric,font=('Sans',24,'bold'),bg='#eef2f6').pack()
        detail=tk.StringVar(value='Virtual motion only — no actuator commands')
        tk.Label(root,textvariable=detail,font=('Sans',12),bg='#eef2f6').pack(pady=5)
        b=tk.Button(root,text='RUN SCENARIO',font=('Sans',14,'bold'),command=node.start); b.pack(pady=14)
        discovery_deadline=time.monotonic()+10
        auto_started=False
        smoke_error=None
        def tick():
            nonlocal auto_started, smoke_error
            for _ in range(8): ex.spin_once(timeout_sec=0.0)
            node.step(); t=node.trial; now=time.monotonic()
            if t:
                x=t.motion(now); canvas.coords(body,50+x,85,120+x,135)
                for item,start in zip(wheels,(59,94)): canvas.coords(item,start+x,127,start+x+18,145)
                canvas.itemconfigure(body,fill='#0d9488' if t.ack is not None else '#dc2626' if t.requested is not None else '#2563eb')
                info.set(f'{t.mode} | AI: '+('DONE' if t.done is not None else 'BUSY' if t.busy is not None else 'WAIT')+' | STOP: '+('ACK' if t.ack is not None else 'REQUESTED' if t.requested is not None else 'WAIT'))
                if t.ack is not None: metric.set(f'STOP → ACK: {(t.ack-t.requested)*1000:.1f} ms')
                elif t.finished(now): metric.set(t.result(now))
                else: metric.set('STOP → ACK: --')
                detail.set(f'{t.result(now)} | boundary: '+('CROSSED' if 120+x>=500 else 'not crossed'))
            else: info.set('Ready — one worker discovered' if node.ready() else 'Waiting for exactly one worker')
            b.configure(state='normal' if node.ready() and (t is None or node.recorded) else 'disabled')
            if args.gui_smoke:
                if not auto_started and node.ready():
                    b.invoke()
                    auto_started=node.trial is not None
                elif not auto_started and now>=discovery_deadline:
                    smoke_error='GUI worker discovery failed'; root.destroy(); return
                elif auto_started and node.recorded:
                    # Verify the displayed stop state and the actual canvas position.
                    expected_x=50+t.motion(now)
                    if t.result(now)!='ACK' or abs(canvas.coords(body)[0]-expected_x)>.01 or not metric.get().startswith('STOP → ACK:'):
                        smoke_error='GUI ACK or canvas state mismatch'
                    root.destroy(); return
            root.after(10,tick)
        root.after(0,tick); root.mainloop()
        if args.gui_smoke and (smoke_error or not node.recorded):
            raise RuntimeError(smoke_error or 'GUI closed before evidence was recorded')

    rclpy.init(args=[])
    node=ex=None
    try:
        if args.role=='worker':
            node=Robot()
            ex=SingleThreadedExecutor() if args.mode in ('single','single_split','no_spin','once','offload') else MultiThreadedExecutor(num_threads=args.threads)
            ex.add_node(node)
            print(f'worker {args.mode} / {args.work} / {effective_threads()} thread(s)',flush=True)
            if args.mode=='no_spin':
                while rclpy.ok(): time.sleep(.1)
            elif args.mode=='once':
                while rclpy.ok():
                    ex.spin_once(timeout_sec=.1); time.sleep(args.loop_delay)
            else: ex.spin()
        else:
            node=Observer(); ex=SingleThreadedExecutor(); ex.add_node(node)
            if args.role=='ui': run_ui(node,ex)
            else:
                for i in range(args.repeat):
                    deadline=time.monotonic()+10
                    while not node.ready() and time.monotonic()<deadline: ex.spin_once(timeout_sec=.05)
                    if not node.start(): raise RuntimeError('worker discovery failed')
                    while not node.recorded:
                        ex.spin_once(timeout_sec=.005); node.step()
                    if node.trial.result(time.monotonic())!='ACK': return 2
                    # Allow periodic traffic and prior trial cleanup between repetitions.
                    end=time.monotonic()+.2
                    while time.monotonic()<end: ex.spin_once(timeout_sec=.01)
    except (KeyboardInterrupt,ExternalShutdownException):
        if args.role=='probe': return 130
    finally:
        if ex is not None: ex.shutdown()
        if node is not None:
            if getattr(node,'pool',None): node.pool.shutdown(wait=True,cancel_futures=True)
            node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()
    return 0

if __name__=='__main__': raise SystemExit(main())
