"""Independent evidence reader. No ROS imports."""
import argparse
import hashlib
import json
import math
import pathlib
import re
import statistics
import sys

def load(path):
    return json.loads(path.read_text())
def events(path):
    data=[json.loads(s) for s in path.read_text().splitlines()]
    if any(not isinstance(r.get('ns'),int) or r.get('schema')!=1 for r in data):
        raise ValueError('invalid trace')
    if any(a['ns']>b['ns'] for a,b in zip(data,data[1:])):
        raise ValueError('nonmonotonic event timestamps')
    return data
def stats(values):
    if not values:return dict(n=0,median=None,p95=None,max=None)
    s=sorted(values)
    return dict(n=len(s),median=statistics.median(s),p95=s[math.ceil(.95*len(s))-1],max=s[-1])
def by_event(data,e):
    return [r for r in data if r['event']==e]
def payload_ok(r,angular=.1):
    a=r.get('linear',[])+r.get('angular',[])
    return len(a)==6 and all(abs(x-y)<1e-9 for x,y in zip(a,[.2,0,0,0,0,angular]))
def pair_duration(entries,ends,key):
    e={r[key]:r['ns'] for r in entries}
    f={r[key]:r['ns'] for r in ends}
    if len(e)!=len(entries) or len(f)!=len(ends) or set(f)-set(e):
        raise ValueError('invalid completion identity')
    vals=[(v-e[k])/1e9 for k,v in f.items()]
    if any(v<0 for v in vals):raise ValueError('negative callback duration')
    return vals,sorted(set(e)-set(f))
def seq_metrics(pub,sub,depth,delay):
    before=by_event(pub,'publish_before')
    after=by_event(pub,'publish_after')
    sent=[r['seq'] for r in after]
    done=by_event(pub,'publish_done')
    ready=by_event(pub,'ready')
    drain=by_event(pub,'drain_done')
    if len(ready)!=1 or len(done)!=1 or len(drain)!=1 or len(before)!=200 or sent!=list(range(1,201)) or [r['seq'] for r in before]!=sent:
        raise ValueError('sender contract')
    s={r['seq']:r['ns'] for r in before}
    if any(r['ns']<s[r['seq']] for r in after) or not ready[0]['ns']<before[0]['ns']<=after[-1]['ns']<=done[0]['ns']<=drain[0]['ns']:
        raise ValueError('invalid sender event boundary')
    cutoff=done[0]['ns']+5_000_000_000
    if drain[0]['ns']<cutoff:raise ValueError('drain shorter than 5s')
    all_entries=by_event(sub,'callback_entry')
    all_ends=by_event(sub,'callback_end')
    all_seq=[r['seq'] for r in all_entries]
    if len(set(all_seq))!=len(all_seq) or set(all_seq)-set(sent) or all_seq!=sorted(all_seq):
        raise ValueError('duplicate/unknown/out of order receive')
    pair_duration(all_entries,all_ends,'seq')
    ent=[r for r in all_entries if r['ns']<cutoff]
    ends=[r for r in all_ends if r['ns']<cutoff]
    dur,unfinished=pair_duration(ent,ends,'seq')
    got={r['seq'] for r in ent};miss=sorted(set(sent)-got)
    first,last=before[0]['ns'],after[-1]['ns']
    span=(last-first)/1e9
    if span<=0:raise ValueError('invalid sender span')
    rate=(len(after)-1)/((after[-1]['ns']-after[0]['ns'])/1e9)
    active=sum(first<=r['ns']<=last for r in ent)
    ages=[(r['ns']-s[r['seq']])/1e6 for r in ent]
    if any(x<0 for x in ages):raise ValueError('negative age')
    internal=[x for x in miss if got and min(got)<x<max(got)]
    head=[x for x in miss if got and x<min(got)]
    tail=[x for x in miss if got and x>max(got)]
    median=stats(dur)['median']
    ok=18<=rate<=22 and span<=15 and bool(got) and median is not None
    if delay==0:ok=ok and len(got)>=190 and len(ends)>=190 and median<.1
    else:ok=ok and median>=.29 and 0<active/span<=4 and active<200 and bool(miss or unfinished)
    return dict(pass_=ok,depth=depth,delay_s=delay,published=len(sent),publish_hz=rate,
                received=len(got),completed=len(ends),missing_at_cutoff=miss,internal_gaps=internal,
                leading_missing=head,trailing_missing=tail,unfinished=unfinished,
                active_receive_hz=active/span,during_send=active,after_send_before_cutoff=len(got)-active,
                callback_s=stats(dur),age_proxy_ms=stats(ages),cutoff_ns=cutoff,
                post_cutoff_entry_count=len(all_entries)-len(ent),post_cutoff_end_count=len(all_ends)-len(ends))
def fixed_metrics(pub,sub,phases,slow=False):
    start=next(r['ns'] for r in phases if r['name']=='measure_start')
    end=next(r['ns'] for r in phases if r['name']=='measure_end')
    cutoff=next(r['ns'] for r in phases if r['name']=='drain_cutoff')
    span=(end-start)/1e9
    send=[r for r in by_event(pub,'publish_after') if start<=r['ns']<end]
    entries=by_event(sub,'callback_entry')
    ends=by_event(sub,'callback_end')
    recv=[r for r in entries if start<=r['ns']<end]
    if not all(payload_ok(r) for r in send+recv):raise ValueError('payload mismatch')
    # Count only completions associated with callbacks that began in the window and ended before cutoff.
    ords={r['ordinal'] for r in recv}
    completed=[r for r in ends if r['ordinal'] in ords and r['ns']<cutoff]
    dur,unfinished=pair_duration(recv,completed,'ordinal')
    intervals=[(b['ns']-a['ns'])/1e6 for a,b in zip(send,send[1:])]
    pr,rr=len(send)/span,len(recv)/span
    ok=18<=pr<=22 and len(send)>=180
    if slow:ok=ok and 0<rr<=4 and bool(dur) and statistics.median(dur)>=.29
    else:ok=ok and 18<=rr<=22 and len(recv)>=180
    return dict(pass_=ok,window_s=span,published=len(send),received=len(recv),completed=len(completed),
                publish_hz=pr,receive_hz=rr,interval_ms=stats(intervals),callback_s=stats(dur),unfinished=unfinished)
def verify(case,path):
    receipt=load(path/'receipt.json');phases=load(path/'phases.json')
    raw={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(path.iterdir()) if p.is_file() and p.name!='independent_report.json'}
    tr={p.stem:events(p) for p in path.glob('*.jsonl')}
    if any(r['run_id']!=receipt['run_id'] for v in tr.values() for r in v):raise ValueError('run identity')
    exits=receipt['exits']
    clean=not receipt['error'] and not receipt['residual'] and all(not x['escalated'] and (x['rc']==0 or (k=='hz' and x['rc'] in (2,130,-2))) for k,x in exits.items())
    checks=all(x['pass_'] for x in receipt['checks'])
    if case in ('python','cpp','twist_slow'):
        metrics=fixed_metrics(tr['publisher'],tr['subscriber_b'],phases,case=='twist_slow')
        if case=='python':
            hz=[float(x) for x in re.findall(r'average rate:\s*([0-9.]+)',(path/'hz.log').read_text())]
            metrics['cli_hz']=hz
            metrics['pass_']=metrics['pass_'] and any(18<=v<=22 for v in hz)
    elif case.startswith('Q'):
        d,s={'Q00':(10,0.),'Q01':(1,.3),'Q02':(10,.3),'Q03':(1,0.)}[case]
        metrics=seq_metrics(tr['publisher'],tr['subscriber_b'],d,s)
    else:
        rec=by_event(tr['subscriber_b'],'callback_entry')
        g=[r['counts'] for r in phases if r['name']=='graph' and r['topic']=='/ch10/lesson/cmd_vel']
        ids={r['pid'] for r in rec}
        ok=len(ids)==1 and bool(rec)
        if case=='restart':
            q0=next(r['ns'] for r in phases if r['name']=='quiet_start')
            q1=next(r['ns'] for r in phases if r['name']=='quiet_end')
            ok=ok and not any(q0<=r['ns']<=q1 for r in rec) and sum(r['ns']>q1 for r in rec)>=5 and all(payload_ok(r) for r in rec)
            ok=ok and g==[[1,1],[0,1],[1,1]]
        elif case=='fanout':
            other=by_event(tr['subscriber_c'],'callback_entry')
            ok=ok and g==[[1,1],[1,2],[1,1]] and len(other)>=5 and all(payload_ok(r) for r in rec+other)
        elif case=='cli':
            ok=ok and all(payload_ok(r,0.) for r in rec) and len(rec)>=10 and len(re.findall(r'publishing #',(path/'wrong.log').read_text(),re.I))==20
            starts={r['child']:r['ns'] for r in phases if r['name']=='start'}
            stops={r['child']:r['ns'] for r in phases if r['name']=='stop'}
            ok=ok and not any(starts['wrong']<=r['ns']<=stops['wrong'] for r in rec) and sum(r['ns']>=starts['restore'] for r in rec)>=5
        metrics=dict(pass_=ok,receiver_pid_count=len(ids),receiver_entries=len(rec),graph_counts=g)
    report=dict(case=case,run_id=receipt['run_id'],source_sha=receipt['source_sha'],raw_sha256=raw,cleanup_pass=clean,runner_checks_pass=checks,metrics=metrics,overall='PASS' if clean and checks and metrics['pass_'] else 'FAIL')
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('path',type=pathlib.Path)
    a=p.parse_args();r=verify(a.case,a.path)
    target=a.path/'independent_report.json'
    with target.open('x') as f:json.dump(r,f,indent=2)
    print(json.dumps({k:v for k,v in r.items() if k!='raw_sha256'}))
    return 0 if r['overall']=='PASS' else 1
if __name__=='__main__':sys.exit(main())
