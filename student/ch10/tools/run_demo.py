"""Bounded Owner WSL2 demo runner. Never connects to a real robot."""
import argparse, json, os, pathlib, re, signal, subprocess, sys, time, uuid
import rclpy
from rclpy.node import Node

TOPIC='/ch10/lesson/cmd_vel'
SEQ='/ch10/lesson/sequence'
FAULT='/ch10/lesson/cmd_velocity'
PY='ch10_topic_py'
CPP='ch10_topic_cpp'

def rows(p):
    if not p.exists(): return []
    result=[]
    for line in p.read_text().splitlines():
        try: result.append(json.loads(line))
        except json.JSONDecodeError: pass  # running writer, verifier rejects final malformed file
    return result

def now(): return time.monotonic_ns()

class Runner:
    def __init__(self, out):
        self.out=out
        out.mkdir(parents=True,exist_ok=False)
        self.run_id=uuid.uuid4().hex
        self.owned={}
        self.exits={}
        self.phases=[]
        self.node=Node('ch10_graph_audit_'+self.run_id[:8],enable_rosout=False)
        self.checks=[]
        self.admitted=False
    def phase(self,name,**kw):
        self.phases.append(dict(name=name,ns=now(),**kw))
        (self.out/'phases.json').write_text(json.dumps(self.phases,indent=2))
    def check(self, name, ok, **kw):
        self.checks.append(dict(id=name,pass_=bool(ok),**kw))
        if not ok: raise RuntimeError(name)
    def start(self,name,argv,trace=True):
        if name in self.owned: raise RuntimeError('duplicate child')
        env=os.environ.copy()
        env.update(CH10_RUN_ID=self.run_id,CH10_QUIET='1',PYTHONUNBUFFERED='1')
        env.pop('CH10_TRACE',None)
        if trace: env['CH10_TRACE']=str(self.out/(name+'.jsonl'))
        with (self.out/(name+'.log')).open('x') as log:
            p=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
        self.owned[name]=p
        self.phase('start',child=name,pid=p.pid,argv=argv)
        return p
    def stop(self,name):
        p=self.owned[name]
        escalated=False
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGINT)
            try: p.wait(4)
            except subprocess.TimeoutExpired:
                escalated=True
                os.killpg(p.pid,signal.SIGTERM)
                try: p.wait(2)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL);p.wait(2)
        self.exits[name]=dict(pid=p.pid,rc=p.returncode,escalated=escalated)
        self.phase('stop',child=name,**self.exits[name])
    def wait(self,pred,seconds=15,allow=()):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            for k,p in self.owned.items():
                if k not in self.exits and k not in allow and p.poll() is not None:
                    raise RuntimeError(f'child {k} exited {p.returncode}')
            if pred(): return
            time.sleep(.1)
        raise RuntimeError('bounded condition timeout')
    def count(self,topic=TOPIC):
        return [self.node.count_publishers(topic),self.node.count_subscribers(topic)]
    def graph(self,topic=TOPIC):
        g=dict(topic=topic,counts=self.count(topic),
               publishers=[dict(node=e.node_name,type=e.topic_type,qos=str(e.qos_profile)) for e in self.node.get_publishers_info_by_topic(topic)],
               subscribers=[dict(node=e.node_name,type=e.topic_type,qos=str(e.qos_profile)) for e in self.node.get_subscriptions_info_by_topic(topic)])
        self.phase('graph',**g)
        return g
    def sub(self,name='subscriber_b',depth=10,delay=0.0,seq=False):
        exe='sequence_subscriber' if seq else 'velocity_subscriber'
        return self.start(name,['ros2','run',PY,exe,'--ros-args','-r','__node:='+name,'-p','depth:='+str(depth),'-p','delay_s:='+str(delay)])
    def pub(self,name='publisher',cpp=False,seq=False):
        pkg=CPP if cpp else PY
        exe='velocity_publisher_cpp' if cpp else ('sequence_publisher' if seq else 'velocity_publisher')
        return self.start(name,['ros2','run',pkg,exe])
    def entries(self,name='subscriber_b'):
        return [r for r in rows(self.out/(name+'.jsonl')) if r['event']=='callback_entry']
    def stable(self,topic=TOPIC,p=1,s=1):
        self.wait(lambda:self.count(topic)==[p,s])
        self.graph(topic)
    def preflight(self):
        time.sleep(2)
        others=[(n,ns) for n,ns in self.node.get_node_names_and_namespaces() if n!=self.node.get_name()]
        self.check('domain_empty',not others,others=others)
        self.check('no_motion_topic',self.count('/cmd_vel')==[0,0])
        self.admitted=True
    def measure(self,cpp=False,depth=10,delay=0.0,observe=False):
        self.sub(depth=depth,delay=delay);self.pub(cpp=cpp)
        self.stable()
        self.wait(lambda:len(self.entries())>=5)
        time.sleep(2)
        self.phase('measure_start');time.sleep(10);self.phase('measure_end')
        self.stop('publisher');time.sleep(5 if delay else .5);self.phase('drain_cutoff')
        self.stop('subscriber_b')
        if observe:
            self.pub('observer_publisher')
            echo=self.start('echo',['ros2','topic','echo',TOPIC,'--once'],False)
            echo.wait(15);self.stop('echo');self.check('echo_rc',echo.returncode==0)
            hz=self.start('hz',['ros2','topic','hz',TOPIC,'--wall-time'],False)
            time.sleep(12);self.stop('hz');self.stop('observer_publisher')
    def restart(self):
        b=self.sub();self.pub();self.stable()
        self.wait(lambda:len(self.entries())>=5)
        self.phase('before_stop',entries=len(self.entries()),pid=b.pid)
        self.stop('publisher');self.stable(p=0)
        end=time.monotonic()+10
        while True:
            count=len(self.entries());time.sleep(1)
            if len(self.entries())==count: break
            if time.monotonic()>end: raise RuntimeError('drain timeout')
        self.phase('quiet_start',entries=count);time.sleep(2)
        self.phase('quiet_end',entries=len(self.entries()))
        self.check('quiet',len(self.entries())==count and b.poll() is None)
        self.pub('publisher_restart');self.stable()
        self.wait(lambda:len(self.entries())>=count+5)
        self.check('restart',b.poll() is None,pid=b.pid,entries=len(self.entries()))
    def fanout(self):
        self.sub();self.pub();self.stable()
        self.sub('subscriber_c');self.stable(s=2)
        a,c=len(self.entries()),len(self.entries('subscriber_c'))
        self.phase('fanout_start',a=a,c=c)
        time.sleep(5)
        self.check('both_receive',len(self.entries())>=a+5 and len(self.entries('subscriber_c'))>=c+5)
        self.stop('subscriber_c');self.stable()
        a=len(self.entries());self.wait(lambda:len(self.entries())>=a+5,5)
        self.check('survivor',True,entries=len(self.entries()))
    def cli(self):
        b=self.sub();self.stable(p=0)
        for name,topic in [('correct',TOPIC),('wrong',FAULT),('restore',TOPIC)]:
            previous=len(self.entries())
            args=['ros2','topic','pub','-r','10','-t','20','-w','0' if name=='wrong' else '1']
            if name!='wrong':args+=['--max-wait-time-secs','8']
            args+=['--keep-alive','0.5',topic,'geometry_msgs/msg/Twist','{linear: {x: 0.2}}']
            p=self.start(name,args,False)
            self.wait(lambda:self.count(topic)[0]==1,10,allow=(name,))
            self.graph(topic)
            p.wait(20);self.stop(name);self.check(name+'_exit',p.returncode==0)
            self.stable(p=0);time.sleep(1)
            added=len(self.entries())-previous
            self.check(name+'_receive',added==0 if name=='wrong' else added>=5,added=added,pid=b.pid)
            if name=='wrong':
                sent=len(re.findall(r'publishing #', (self.out/(name+'.log')).read_text(),re.I))
                self.check('wrong_actual_send',sent==20,count=sent)
        self.check('same_subscriber',b.poll() is None)
    def queue(self,depth,delay):
        self.sub(depth=depth,delay=delay,seq=True);p=self.pub(seq=True)
        self.wait(lambda:p.poll() is not None,42,allow=('publisher',))
        self.stop('publisher');self.check('sender_rc',p.returncode==0)
        self.stop('subscriber_b')
    def close(self,error):
        for k in reversed(list(self.owned)):
            if k not in self.exits:
                self.stop(k)
        # CLI may create a daemon in the otherwise empty admitted domain.
        # Stop only this isolated domain's daemon, never a different session.
        if self.admitted and any(k in self.owned for k in ('echo','hz','correct','wrong','restore')):
            d=subprocess.run(['ros2','daemon','stop'],capture_output=True,text=True,timeout=10)
            (self.out/'daemon_stop.log').write_text(d.stdout+d.stderr)
            self.phase('daemon_stop',rc=d.returncode)
        # Wait for all owned endpoint discovery to disappear; graph audit itself remains.
        time.sleep(2)
        residual=[(n,ns) for n,ns in self.node.get_node_names_and_namespaces() if n!=self.node.get_name()]
        (self.out/'receipt.json').write_text(json.dumps(dict(run_id=self.run_id,error=error,checks=self.checks,
          exits=self.exits,residual=residual,source_sha=os.getenv('CH10_SOURCE_SHA')),indent=2))
        self.node.destroy_node()
        return not error and not residual and all(not e['escalated'] and (e['rc']==0 or k=='hz' and e['rc'] in (2,130,-2)) for k,e in self.exits.items())

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('out',type=pathlib.Path);ap.add_argument('case',choices=['python','cpp','restart','fanout','cli','twist_slow','Q00','Q01','Q02','Q03'])
    a=ap.parse_args()
    if os.getenv('ROS_DOMAIN_ID')!='94' or os.getenv('ROS_AUTOMATIC_DISCOVERY_RANGE')!='LOCALHOST':
        raise SystemExit('unsafe environment')
    rclpy.init()
    r=Runner(a.out.resolve());error=None
    try:
        r.preflight()
        if a.case=='python':r.measure(observe=True)
        elif a.case=='cpp':r.measure(cpp=True)
        elif a.case=='twist_slow':r.measure(depth=1,delay=.3)
        elif a.case=='restart':r.restart()
        elif a.case=='fanout':r.fanout()
        elif a.case=='cli':r.cli()
        else:
            d,s={'Q00':(10,0.),'Q01':(1,.3),'Q02':(10,.3),'Q03':(1,0.)}[a.case]
            r.queue(d,s)
    except Exception as e:
        error=repr(e)
        print(error,file=sys.stderr)
    finally:
        ok=r.close(error);rclpy.try_shutdown()
    return 0 if ok else 1
if __name__=='__main__':sys.exit(main())
