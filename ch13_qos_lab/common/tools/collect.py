"""Shared control plane and manual collector. No private expected results.
Run only in an explicitly allocated isolated Ubuntu 24.04 Native or container environment.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
sys.dont_write_bytecode=True

LAB = Path(__file__).resolve().parents[2]
CASES = ('D01-P','D01-S','D02-RR','D02-RB','D02-BR','D02-BB','D02-REC',
         'D03-TT','D03-TV','D03-VT','D03-VV')
LIMIT = {c: (100 if c.startswith('D01') else 65 if c=='D02-REC' else 35 if c.startswith('D02') else 45) for c in CASES}
SYSTEM_TOPICS = {'/rosout', '/parameter_events'}
OVERRIDES = ('ROS_STATIC_PEERS','ROS_DISCOVERY_SERVER','ROS_LOCALHOST_ONLY',
             'FASTRTPS_DEFAULT_PROFILES_FILE','FASTDDS_DEFAULT_PROFILES_FILE',
             'RMW_FASTRTPS_USE_QOS_FROM_XML','ROS_SECURITY_ENABLE','ROS_SECURITY_KEYSTORE',
             'ROS_SECURITY_STRATEGY','CYCLONEDDS_URI','FASTDDS_BUILTIN_TRANSPORTS',
             'RMW_FASTRTPS_PUBLICATION_MODE')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def dump(path, obj):
    with Path(path).open('x', encoding='utf8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,sort_keys=True)
        f.write('\n')

def run_text(cmd, cwd=None):
    return subprocess.check_output(cmd,cwd=cwd,text=True,timeout=8).strip()

def runtime_preflight(domain):
    osrelease = Path('/etc/os-release').read_text()
    if not re.search(r'^ID=ubuntu$',osrelease,re.M) or not re.search(r'^VERSION_ID="?24\.04"?$',osrelease,re.M):
        raise RuntimeError('HOLD: requires Ubuntu 24.04; actual environment differs')
    # R03: allow an actual Ubuntu container, not a simulated OS or VM/WSL.
    # Docker/Podman markers accommodate minimal images without systemd tools.
    try:
        virt = subprocess.run(['systemd-detect-virt'],capture_output=True,text=True,timeout=3)
        virt_name = virt.stdout.strip()
        if virt_name != 'none':
            container = subprocess.run(['systemd-detect-virt','--container'],
                                       capture_output=True,text=True,timeout=3)
            if container.returncode != 0 or container.stdout.strip() != virt_name:
                raise RuntimeError('HOLD: unsupported or unconfirmed container')
    except FileNotFoundError:
        if Path('/.dockerenv').is_file():
            virt_name = 'docker'
        elif Path('/run/.containerenv').is_file():
            virt_name = 'podman'
        else:
            raise RuntimeError('HOLD: virtualization status unavailable')
    containers = ('docker','podman','container-other','lxc','lxc-libvirt','systemd-nspawn','openvz')
    details = {}
    if virt_name in containers:
        # Require a provisioned, disconnected OCI/container network (e.g. --network none).
        # The image digest is supplied by the launcher and must also be verified externally.
        image = os.environ.get('CH13_CONTAINER_IMAGE_DIGEST','')
        interfaces = sorted(line.split(':',1)[0].strip() for line in
                            Path('/proc/net/dev').read_text().splitlines()[2:] if ':' in line)
        if not re.fullmatch(r'sha256:[0-9a-f]{64}',image) or interfaces != ['lo']:
            raise RuntimeError('HOLD: pinned container image and loopback-only network required')
        ns = os.readlink('/proc/self/ns/net')
        if not re.fullmatch(r'net:\[\d+\]',ns):
            raise RuntimeError('HOLD: network namespace unavailable')
        # Actual local UDP round trip, not merely a successful bind.
        try:
            with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
                sock.bind(('127.0.0.1',0))
                sock.settimeout(2)
                sock.sendto(b'ch13-preflight',sock.getsockname())
                if sock.recvfrom(64)[0] != b'ch13-preflight':
                    raise RuntimeError('HOLD: loopback UDP payload mismatch')
        except OSError as exc:
            raise RuntimeError('HOLD: loopback UDP unavailable') from exc
        details = dict(image_digest=image,interfaces=interfaces,netns=ns,loopback_udp=True)
    elif virt_name != 'none' or 'microsoft' in os.uname().release.lower():
        raise RuntimeError('HOLD: unsupported VM/WSL or unknown native status')
    if sys.version_info[:2] != (3,12) or not Path('/opt/ros/jazzy/setup.bash').is_file():
        raise RuntimeError('HOLD: Python 3.12 and installed Jazzy required')
    expected = dict(ROS_DISTRO='jazzy',ROS_DOMAIN_ID=str(domain),
                    ROS_AUTOMATIC_DISCOVERY_RANGE='LOCALHOST',RMW_IMPLEMENTATION='rmw_fastrtps_cpp')
    if not 0<=domain<=101 or any(os.environ.get(k)!=v for k,v in expected.items()):
        raise RuntimeError('HOLD: explicit domain/RMW/discovery environment required')
    if any(os.environ.get(k) for k in OVERRIDES) or (Path.cwd()/'DEFAULT_FASTRTPS_PROFILES.xml').exists() or (Path.cwd()/'DEFAULT_FASTDDS_PROFILES.xml').exists():
        raise RuntimeError('HOLD: discovery/QoS/security override')
    # Human allocation is a stated prerequisite; a domain is not a security boundary.
    from rclpy.utilities import get_rmw_implementation_identifier
    if get_rmw_implementation_identifier()!='rmw_fastrtps_cpp':
        raise RuntimeError('HOLD: selected RMW not active')
    versions = run_text(['dpkg-query','-W','-f=${Package}=${Version}\n','ros-jazzy-rclpy','ros-jazzy-rmw-fastrtps-cpp'])
    return dict(os_release=osrelease,kernel=os.uname().release,virt=virt_name,
                python=sys.version.split()[0],packages=versions,env=expected,
                boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),**details)

def profile(case, role, recover=False):
    # Input conditions only. Expected compatibility belongs to the private validator.
    if case.startswith('D01'):
        return dict(rel='R',dur='V',depth=10,profile='explicit')
    if case=='D02-REC':
        return dict(rel='R',dur='V',depth=5,profile='sensor' if role=='publisher' or recover else 'default10')
    code = case.split('-')[1]
    if case.startswith('D03'):
        return dict(rel='R',dur='TL' if code[role=='subscriber']=='T' else 'V',depth=5,profile='explicit')
    values = {'RR':('R','R'),'RB':('R','BE'),'BR':('BE','R'),'BB':('BE','BE')}
    return dict(rel=values[code][role=='subscriber'],dur='V',depth=5,profile='explicit')

class Supervisor:
    def __init__(self,args):
        self.a=args
        self.out=Path(args.out).resolve()
        self.run=uuid.uuid4().hex
        self.ns=f'/ch13/r_{self.run}/c_{args.case.lower().replace("-","_")}'
        self.kind='scan' if args.case.startswith('D02') else 'seq'
        self.topic=self.ns+'/'+self.kind
        self.current={}
        self.all=[]
        self.epochs={}
        self.counter=0
        self.lock=None
        self.trace=None
        self.deadline=time.monotonic()+LIMIT[args.case]
        self.meta={}
        self.recovery=False
        self.phase_name=None
        self.clean=False

    def preflight(self):
        self.meta=runtime_preflight(self.a.domain)
        # Enforce trusted local installed worker package and capture exact source and policy.
        from ch13_qos_lab import trace
        self.trace_mod=trace
        from ch13_qos_lab import worker, graph_probe, payload
        srcdir=LAB/'common/ws/src/ch13_qos_lab/ch13_qos_lab'
        for module in (trace,worker,graph_probe,payload):
            if sha(module.__file__)!=sha(srcdir/Path(module.__file__).name):
                raise RuntimeError('HOLD: installed module differs from fixed source')
        policy=Path(self.a.policy_dir).resolve(strict=True)/'policy_choices.py'
        if not policy.is_file() or policy.is_symlink():
            raise ValueError('policy file missing or symlink')
        # For private validation a clean git checkout is required, including no untracked edits.
        if self.a.private:
            root=Path(run_text(['git','rev-parse','--show-toplevel'],LAB))
            git_sha=run_text(['git','rev-parse','HEAD'],root)
            dirty=run_text(['git','status','--porcelain'],root)
        else:
            root=LAB.parent
            git_sha=self.a.source_id
            dirty='student work copy; source hashes recorded'
            if not git_sha or not re.fullmatch(r'[a-fA-F0-9]{40}|[a-fA-F0-9]{64}',git_sha):
                raise RuntimeError('HOLD: student approved source SHA/ZIP hash required')
        if self.a.private and dirty:
            raise RuntimeError('HOLD: private validation requires clean fixed source checkout')
        contract=root/'docs/ch13/P03/R01/CH13_DEMO_CONTRACT_MATRIX.json'
        self.source=dict(git_sha=git_sha,git_status=dirty,policy_sha256=sha(policy),
                         contract_sha256=sha(contract) if contract.is_file() else None,
                         file_hashes={str(p.relative_to(LAB)):sha(p) for p in LAB.rglob('*')
                                      if p.is_file() and (p.suffix in ('.py','.xml','.cfg','.json') or p.parent.name=='resource')
                                      and '__pycache__' not in p.parts})
        if self.a.private and Path(self.a.policy_dir).resolve()!=LAB/'solution':
            raise RuntimeError('HOLD: private official run must use fixed Solution')
        if self.a.private and not contract.is_file():
            raise RuntimeError('HOLD: fixed contract missing')
        self.out.mkdir(parents=False,exist_ok=False)
        (self.out/'events').mkdir()
        (self.out/'streams').mkdir()
        self.trace=trace.Trace(self.out/'events/supervisor-0.jsonl',self.run,self.a.case,0,'supervisor',uuid.uuid4().hex)
        self.trace.emit('process_start')
        lockpath=Path('/tmp')/f'ch13-domain-{os.getuid()}-{self.a.domain}.lock'
        fd=os.open(lockpath,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        self.lock=os.fdopen(fd,'w')
        fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.start('graph')
        self.stable([],max_s=12)
        self.trace.emit('preflight_ok',namespace=self.ns,topic=self.topic)

    def rows(self,p):
        if not p['trace'].exists():
            return []
        # A writer flushes one complete line at a time; ignore partial final line while live.
        return [json.loads(x) for x in p['trace'].read_text().splitlines() if x.endswith('}')]

    def wait(self,p,pred,max_s,monitor=False):
        next_probe=0.0
        until=min(self.deadline,time.monotonic()+max_s)
        while time.monotonic()<until:
            for row in self.rows(p):
                if pred(row):
                    return row
            if monitor and time.monotonic()>=next_probe:
                self.graph()
                next_probe=time.monotonic()+.2
            if p['proc'].poll() is not None:
                raise RuntimeError(f'{p["actor"]} exit {p["proc"].returncode}')
            time.sleep(.025)
        raise TimeoutError(f'{p["actor"]}: command/ready deadline')

    def start(self,role):
        if role in self.current:
            raise ValueError('role already live')
        if time.monotonic()>=self.deadline:
            raise TimeoutError('case deadline')
        epoch=self.epochs.get(role,0)+1
        self.epochs[role]=epoch
        token=uuid.uuid4().hex
        name=f'{role}-{epoch}'
        path=self.out/'events'/f'{name}.jsonl'
        argv=[sys.executable,'-m','ch13_qos_lab.graph_probe' if role=='graph' else 'ch13_qos_lab.worker',
              '--run',self.run,'--case',self.a.case,'--namespace',self.ns,'--uuid',token,
              '--trace',str(path),'--actor',role,'--epoch',str(epoch),'--kind',self.kind]
        if role!='graph':
            cfg=profile(self.a.case,role,self.recovery)
            for k,v in cfg.items():
                argv += ['--'+k,str(v)]
            argv += ['--policy-dir',str(Path(self.a.policy_dir).resolve())]
            if self.a.selection:
                if self.a.private:
                    raise ValueError('selection variation cannot be official suite')
                argv += ['--selection',self.a.selection]
                offer=profile(self.a.case,'publisher',self.recovery)
                argv += ['--offer-rel',offer['rel'],'--offer-dur',offer['dur']]
        with (self.out/'streams'/f'{name}.stdout').open('xb') as f, (self.out/'streams'/f'{name}.stderr').open('xb') as e:
            child=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=f,stderr=e,text=True,start_new_session=True,shell=False,
                                   env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
        p=dict(actor=role,epoch=epoch,uuid=token,pid=child.pid,proc=child,trace=path,argv=argv,
               start_ticks=self.trace_mod.ticks(child.pid),signals=[])
        self.current[role]=p
        self.all.append(p)
        self.trace.emit('child_start',actor=role,epoch=epoch,uuid=token,pid=child.pid,start_ticks=p['start_ticks'],argv=argv)
        row=self.wait(p,lambda r:r['event']=='process_ready',5)
        if row['process_uuid']!=token or row['pid']!=child.pid or row['start_ticks']!=p['start_ticks']:
            raise RuntimeError('child identity mismatch')
        return p

    def command(self,role,op,ids=None):
        p=self.current[role]
        self.counter+=1
        cmd=dict(id=str(self.counter),op=op)
        if ids is not None:
            cmd['ids']=ids
        self.trace.emit('command',actor=role,uuid=p['uuid'],**cmd)
        p['proc'].stdin.write(json.dumps(cmd)+'\n')
        p['proc'].stdin.flush()
        row=self.wait(p,lambda r:r['event']=='ack' and r['fields'].get('command_id')==cmd['id'],3 if op=='STOP' else 5,monitor=op.startswith('SEND'))
        return row['fields']

    def graph(self):
        snapshot=self.command('graph','SNAPSHOT')['snapshot']
        roles={p['actor'] for p in self.all}
        for node,ns in snapshot['nodes']:
            if ns!=self.ns or node not in roles:
                raise RuntimeError(f'HOLD: unexpected node {node} {ns}')
        if any(name not in SYSTEM_TOPICS|{self.topic} for name,_ in snapshot['topics']):
            raise RuntimeError('HOLD: foreign topic')
        for e in snapshot['endpoints']:
            # Fast DDS can discover an endpoint before its participant name arrives.
            # This exact placeholder is pending discovery, never stable proof.
            pending=(e['node_name']=='_NODE_NAME_UNKNOWN_' and e['namespace']=='_NODE_NAMESPACE_UNKNOWN_')
            if (e['resolved_name']!=self.topic or e['kind'] not in ('publisher','subscriber')
                    or (not pending and (e['namespace']!=self.ns or e['node_name']!=e['kind']))):
                raise RuntimeError('HOLD: foreign endpoint')
        return snapshot

    def stable(self,roles,max_s=12):
        until=min(self.deadline,time.monotonic()+max_s)
        previous=None
        n=0
        while time.monotonic()<until:
            s=self.graph()
            ep=sorted(s['endpoints'],key=lambda x:x['kind'])
            if (all(e['node_name']==e['kind'] and e['namespace']==self.ns for e in ep) and
                    sorted(e['kind'] for e in ep)==sorted(roles) and
                    sorted(n for n,ns in s['nodes'])==sorted(['graph']+roles)):
                key=json.dumps(ep,sort_keys=True)
                n=n+1 if key==previous else 1
                previous=key
                if n>=3:
                    self.trace.emit('graph_stable',roles=roles,snapshot=s)
                    return s
            else:
                n=0
                previous=None
            time.sleep(.2)
        raise TimeoutError('graph did not stabilize')

    def phase(self,name,roles):
        if self.phase_name is not None:
            raise RuntimeError('phase overlap')
        self.phase_name=name
        self.trace.emit('phase_start',name=name)
        self.stable(roles)
        # Match is observed, not used as a SEND gate (critical for negative comparisons).
        for role in roles:
            self.command(role,'SNAPSHOT')

    def end(self):
        self.trace.emit('phase_end',name=self.phase_name)
        self.phase_name=None

    def observe(self,seconds):
        until=time.monotonic()+seconds
        if until>self.deadline:
            raise TimeoutError('case deadline')
        while time.monotonic()<until:
            self.graph()
            time.sleep(min(.2,max(0,until-time.monotonic())))

    def terminate(self,role):
        p=self.current[role]
        child=p['proc']
        try:
            if child.poll() is None:
                stop_deadline=time.monotonic()+3
                self.command(role,'STOP')
                child.wait(timeout=max(0,stop_deadline-time.monotonic()))
        except Exception:
            pass
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGKILL):
            if child.poll() is not None:
                break
            # Owned PID + start ticks + process group leader, never global kill.
            if self.trace_mod.ticks(child.pid)!=p['start_ticks'] or os.getpgid(child.pid)!=child.pid:
                raise RuntimeError('process identity changed; refuse signal')
            p['signals'].append(sig.name)
            self.trace.emit('signal',actor=role,uuid=p['uuid'],signal=sig.name)
            os.killpg(child.pid,sig)
            try:
                child.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass
        if child.poll() is None:
            raise RuntimeError('owned child not reaped')
        child.stdin.close()
        self.trace.emit('child_exit',actor=role,uuid=p['uuid'],rc=child.returncode,signals=p['signals'])
        del self.current[role]

    def collect(self,error=None):
        errors=[]
        graph_clean=False
        if self.trace is None:
            return
        for role in ('subscriber','publisher'):
            if role in self.current:
                try:
                    self.terminate(role)
                except Exception as exc:
                    errors.append(str(exc))
        if 'graph' in self.current:
            try:
                self.stable([])
                graph_clean=True
            except Exception as exc:
                errors.append(str(exc))
            try:
                self.terminate('graph')
            except Exception as exc:
                errors.append(str(exc))
        children=[{k:p[k] for k in ('actor','epoch','uuid','pid','start_ticks','argv','signals')}
                  |{'rc':p['proc'].poll()} for p in self.all]
        clean=not errors and not self.current and graph_clean and all(p['rc']==0 and not p['signals'] for p in children)
        if self.lock is not None:
            self.lock.close()
        cleanup=dict(clean=clean,graph_clean=graph_clean,children=children,errors=errors)
        self.clean=clean
        self.trace.emit('cleanup',**cleanup)
        self.trace.emit('process_exit',rc=0 if clean and error is None else 1)
        self.trace.close()
        dump(self.out/'cleanup.json',cleanup)
        dump(self.out/'manifest.json',dict(schema_version=1,run_id=self.run,case_id=self.a.case,
             round=self.a.round,kind=self.kind,namespace=self.ns,topic=self.topic,domain=self.a.domain,
             environment=self.meta,source=self.source,utc=datetime.now(timezone.utc).isoformat(),
             budget_s=LIMIT[self.a.case],mode='official' if self.a.private else 'student',
             selection=self.a.selection,runner_error=error,children=children,argv=sys.argv))
        dump(self.out/'sha256sums.json',{str(p.relative_to(self.out)):sha(p)
             for p in self.out.rglob('*') if p.is_file()})

def arguments(private=False):
    p=argparse.ArgumentParser()
    p.add_argument('--case',required=True,choices=CASES)
    p.add_argument('--policy-dir',required=True)
    p.add_argument('--out',required=True)
    p.add_argument('--domain',required=True,type=int)
    p.add_argument('--round',type=int,choices=(1,2,3),default=1)
    p.add_argument('--interactive',action='store_true')
    p.add_argument('--source-id',help='approved student source commit or ZIP hash')
    p.add_argument('--selection',choices=('reliability','durability'))
    p.set_defaults(private=private)
    return p

def manual(s):
    # Students supply phase names, commands and IDs; never print an expected answer.
    while time.monotonic()<s.deadline:
        import select
        print('START/STOP publisher|subscriber, PHASE name, END, SNAPSHOT, SEND ids, SEND_HISTORY ids, SEND_NEW ids, OBSERVE seconds, RECOVER, QUIT',flush=True)
        if not select.select([sys.stdin],[],[],max(0,s.deadline-time.monotonic()))[0]:
            raise TimeoutError('manual case deadline')
        line=sys.stdin.readline().strip().split()
        if not line or line[0]=='QUIT':
            break
        op=line[0].upper()
        if op=='START':
            role={'writer':'publisher','reader':'subscriber'}.get(line[1],line[1])
            if role not in ('publisher','subscriber'):
                raise ValueError('role')
            s.start(role)
        elif op=='STOP':
            role={'writer':'publisher','reader':'subscriber'}.get(line[1],line[1])
            if role not in ('publisher','subscriber'):
                raise ValueError('role')
            s.terminate(role)
        elif op=='PHASE':
            s.phase(line[1],[r for r in ('publisher','subscriber') if r in s.current])
        elif op=='END':
            s.end()
        elif op=='SNAPSHOT':
            print(json.dumps(s.graph(),ensure_ascii=False))
        elif op in ('SEND','SEND_HISTORY','SEND_NEW'):
            s.command('publisher',op,[int(i) for i in line[1].split(',')])
        elif op=='OBSERVE':
            s.observe(float(line[1]))
        elif op=='RECOVER' and s.a.case=='D02-REC':
            s.recovery=True
        else:
            raise ValueError('unknown command')

def execute(args, body):
    s=Supervisor(args)
    error=None
    try:
        s.preflight()
        body(s)
    except BaseException as exc:
        error=repr(exc)
        print(error,file=sys.stderr)
    finally:
        s.collect(error)
    return 1 if error or not s.clean else 0

if __name__=='__main__':
    a=arguments().parse_args()
    if not a.interactive:
        raise SystemExit('manual mode requires --interactive')
    if (a.selection=='reliability' and not a.case.startswith('D02') or
        a.selection=='durability' and not a.case.startswith('D03')):
        raise SystemExit('selection does not match lab')
    if a.selection and a.case=='D02-REC':
        raise SystemExit('original profile recovery is not single-policy selection')
    raise SystemExit(execute(a,manual))
