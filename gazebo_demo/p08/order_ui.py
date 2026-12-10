"""Tk order console: independent ROS node, simulation-only. Automated button invocation for QA."""
import argparse,json,time,uuid,threading,queue
from pathlib import Path
import tkinter as tk
from tkinter import ttk
import rclpy
from rclpy.node import Node
from rclpy.executors import SingleThreadedExecutor
from std_msgs.msg import String
from .contract import TABLES,HOME
from .controller import ORDER,STATUS,TERMINAL
from gazebo_demo.p07.common import Trace

class OrderUI(Node):
    def __init__(self,t):
        super().__init__("p08_order_ui")
        self.t=t;self.lock=threading.Lock();self.job=None;self.table=None;self.active=False
        self.events=queue.Queue(maxsize=16)
        self.pub=self.create_publisher(String,ORDER,10)
        self.sub=self.create_subscription(String,STATUS,self.receive,10)
        self.timer=self.create_timer(.15,self.heartbeat)
    def send(self,kind):
        self.pub.publish(String(data=json.dumps(dict(kind=kind,id=self.job,table=self.table))))
        if kind!="HEARTBEAT":self.t.event("ui_send",kind=kind,job=self.job,table=self.table)
    def start(self,table):
        with self.lock:
            if self.job is None:
                self.job=uuid.uuid4().hex;self.table=table;self.active=True
            self.send("START")
    def stop(self):
        with self.lock:
            if self.job is not None:self.send("STOP")
    def heartbeat(self):
        with self.lock:
            if self.active:self.send("HEARTBEAT")
    def receive(self,m):
        try:d=json.loads(m.data)
        except ValueError:return
        self.t.event("status_rx",**d)
        if self.events.full():
            try:self.events.get_nowait()
            except queue.Empty:pass
        self.events.put_nowait(d)

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--table",choices=TABLES,default="T01")
    p.add_argument("--auto",choices=["normal","stop","sensor","service_timeout","duplicate","close"])
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);t=Trace(a.out/"events.jsonl")
    rclpy.init();n=OrderUI(t);ex=SingleThreadedExecutor();ex.add_node(n)
    th=threading.Thread(target=ex.spin,daemon=True);th.start()
    root=tk.Tk();root.title("CH09 P08 Serving Robot — Order Console");root.geometry("900x650");root.configure(bg="#eef2f6")
    tk.Label(root,text="CH09  |  SERVING ROBOT",font=("Sans",23,"bold"),bg="#eef2f6",fg="#14293d").pack(pady=12)
    frame=tk.Frame(root,bg="#eef2f6");frame.pack()
    table=tk.StringVar(value=a.table);ttk.Combobox(frame,textvariable=table,values=list(TABLES),state="readonly",width=10).pack(side="left",padx=8)
    b=tk.Button(frame,text="START",bg="#087f83",fg="white",width=13,command=lambda:n.start(table.get()));b.pack(side="left",padx=8)
    stop=tk.Button(frame,text="STOP",bg="#b83e43",fg="white",width=13,command=n.stop);stop.pack(side="left",padx=8)
    info=tk.StringVar(value="WAITING FOR ROS GRAPH");detail=tk.StringVar(value="No motion command");metrics=tk.StringVar(value="Awaiting telemetry");history=tk.StringVar(value="IDLE")
    tk.Label(root,textvariable=info,font=("Sans",22,"bold"),bg="#eef2f6").pack(pady=10)
    canvas=tk.Canvas(root,width=650,height=285,bg="white",highlightthickness=0);canvas.pack()
    def xy(x,y):return 170+x*120,142-y*85
    for name,(x,y) in TABLES.items():
        px,py=xy(x-HOME[0]+1.55,y)
        canvas.create_rectangle(px-48,py-28,px+48,py+28,fill="#d9772b",outline="")
        canvas.create_text(px,py,text=name,fill="white",font=("Sans",15,"bold"))
        px,py=xy(x-HOME[0],y)
        canvas.create_line(170,142,px,py,fill="#94a3b8",dash=(5,4),width=2)
        canvas.create_oval(px-6,py-6,px+6,py+6,fill="#087f83")
    canvas.create_text(170,168,text="HOME",fill="#334155")
    robot=canvas.create_oval(158,130,182,154,fill="#087f83",outline="")
    tk.Label(root,textvariable=detail,font=("Sans",12),bg="#eef2f6").pack(pady=8)
    tk.Label(root,textvariable=metrics,font=("Sans",12,"bold"),bg="#eef2f6",fg="#087f83").pack(pady=5)
    tk.Label(root,textvariable=history,font=("Sans",10),bg="#eef2f6",wraplength=860).pack(pady=8)
    states=[]
    started=False;action=False;begin=time.monotonic();terminal=None
    def close():
        n.stop();root.destroy()
    root.protocol("WM_DELETE_WINDOW",close)
    def tick():
        nonlocal started,action,terminal
        d=None
        while True:
            try:d=n.events.get_nowait()
            except queue.Empty:break
        if d:
            state=d["state"];info.set(state+"   "+str(d.get("table") or ""))
            pose=d.get("pose");scan=d.get("scan");cmd=d.get("command")
            if pose:
                x,y=xy(*pose[:2]);canvas.coords(robot,x-12,y-12,x+12,y+12)
            ptext="—" if pose is None else f"x={pose[0]:.2f}m  y={pose[1]:.2f}m  yaw={pose[2]:.2f}rad"
            ctext="—" if cmd is None else f"v={cmd[0]:.2f}m/s  w={cmd[1]:.2f}rad/s"
            detail.set(f"{ptext}   |   {ctext}   |   {d.get('reason','')}")
            def ms(key):
                value=d.get(key);return "—" if value is None else f"{value:.0f} ms"
            metrics.set(f"Control {ms('control_gap_ms')} / target 20ms    Scan age {ms('scan_age_ms')}    Image age {ms('image_age_ms')}")
            if not states or states[-1]!=state:states.append(state);history.set(" → ".join(states))
            if a.auto and not started and state=="IDLE" and n.pub.get_subscription_count()==1:
                b.invoke();started=True
            if a.auto and started and not action and state=="TO_TABLE" and pose and abs(pose[0])+abs(pose[1])>.04:
                if a.auto=="stop":stop.invoke();action=True
                elif a.auto=="duplicate":b.invoke();action=True
                elif a.auto=="close":t.event("ui_abrupt_close");root.destroy();return
            if state in TERMINAL and started:
                if terminal is None:terminal=time.monotonic();t.event("ui_terminal",state=state,reason=d.get("reason"))
        if a.auto and terminal is not None and time.monotonic()-terminal>1.2:root.destroy();return
        if a.auto and time.monotonic()-begin>180:t.event("ui_timeout");root.destroy();return
        root.after(50,tick)
    root.after(0,tick)
    try:root.mainloop()
    finally:
        with n.lock:n.active=False
        ex.shutdown(timeout_sec=5);th.join(5);n.destroy_node()
        if rclpy.ok():rclpy.shutdown()
        t.close()
    return 0
if __name__=="__main__":raise SystemExit(main())
