#!/usr/bin/env python3
"""Evidence gate: verify every intended trial, including expected no-spin timeout."""
import argparse, csv, math
from collections import defaultdict
from statistics import median

PLANS = {
 'basic': [('single',2,'wait',.5),('default',2,'wait',.5),('split',2,'wait',.5)],
 'spin': [('no_spin',1,'wait',.5),('single',1,'wait',.5),('once',1,'wait',0),('once',1,'wait',.5)],
 'threads': [('split',n,'wait',.5) for n in (1,2,4,8)],
 'groups': [(m,2,'wait',.5) for m in ('single_split','default','split','reentrant')],
 'work': [('split',2,w,.5) for w in ('wait','cpu')],
 'process': [(m,2,'cpu',.5) for m in ('split','offload')],
 'application': [(m,2,'wait',.5) for m in ('single','default','split','offload')],
}
def label(mode,n,work,loop,delay):
    return f'{mode}/threads={n}/work={work}/loop={loop}/delay={delay}'

def validate(rows, study, repeat, delay=3.0):
    errors=[]; grouped=defaultdict(list); seen=set()
    for r in rows:
        key=r.get('trial')
        if not key or key in seen: errors.append('missing or duplicate trial ID')
        seen.add(key); grouped[r.get('condition')].append(r)
    expected={label(*p,delay):p for p in PLANS[study]}
    if set(grouped)!=set(expected): errors.append(f'condition mismatch: expected {sorted(expected)}, got {sorted(str(x) for x in grouped)}')
    def num(r,k,minimum=0):
        try:
            x=float(r[k]); assert math.isfinite(x) and x>=minimum; return x
        except (ValueError, TypeError, KeyError, AssertionError):
            errors.append(f'{r.get("trial")}: invalid {k}'); return None
    for condition,(mode,n,work,loop) in expected.items():
        items=grouped.get(condition,[])
        if len(items)!=(1 if mode=='no_spin' else repeat): errors.append(f'{condition}: trial count {len(items)}')
        lat=[]
        for r in items:
            if mode=='no_spin':
                if r.get('result')!='TIMEOUT' or any(r.get(k) not in ('',None) for k in ('stop_to_ack_ms','stop_to_callback_ms','ai_observed_ms')): errors.append(f'{condition}: expected no-spin timeout without fabricated timing')
                continue
            if r.get('result')!='ACK': errors.append(f'{condition}: expected ACK, got {r.get("result")}'); continue
            effective=1 if mode in ('single','single_split','once','offload') else n
            if r.get('mode')!=mode or r.get('work')!=work or num(r,'threads')!=effective or num(r,'delay_s')!=delay: errors.append(f'{condition}: actual runtime metadata mismatch')
            ack=num(r,'stop_to_ack_ms'); entered=num(r,'stop_to_callback_ms'); ai=num(r,'ai_observed_ms')
            num(r,'worker_cpu_ms'); num(r,'ai_cpu_ms'); num(r,'virtual_travel_px')
            if ack is not None: lat.append(ack)
            if ack is not None and entered is not None and entered>ack+.01: errors.append(f'{condition}: callback timestamp after ACK')
            if ai is not None and ai<delay*1000-100: errors.append(f'{condition}: AI observed duration too short')
            if r.get('boundary_crossed') not in ('0','1'): errors.append(f'{condition}: invalid boundary flag')
            if study=='application':
                for k in ('control','sensor'):
                    samples=num(r,k+'_samples')
                    # Blocking conditions can legitimately miss all samples in this observation window.
                    if samples:
                        p95=num(r,k+'_p95_ms'); maximum=num(r,k+'_max_ms')
                        if p95 is not None and maximum is not None and p95>maximum: errors.append(f'{condition}: invalid interval statistics')
                    elif mode in ('split','offload'): errors.append(f'{condition}: missing {k} samples')
        if study=='basic' and lat:
            med=median(lat); print(f'{condition}: median {med:.3f} ms')
            if mode in ('single','default') and (med<1500 or any(r.get('boundary_crossed')!='1' for r in items)): errors.append(f'{condition}: blocking contrast not reproduced')
            if mode=='split' and (med>250 or any(r.get('boundary_crossed')!='0' for r in items)): errors.append(f'{condition}: responsive contrast not reproduced')
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('csv'); p.add_argument('--study',choices=PLANS,required=True); p.add_argument('--repeat',type=int,required=True); p.add_argument('--delay',type=float,default=3.0); a=p.parse_args()
    with open(a.csv,encoding='utf-8',newline='') as f: errors=validate(list(csv.DictReader(f)),a.study,a.repeat,a.delay)
    print('HOLD: '+'\n'.join(errors) if errors else f'PASS: {a.study} evidence gate'); return int(bool(errors))
if __name__=='__main__': raise SystemExit(main())
