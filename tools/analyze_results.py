#!/usr/bin/env python3
import argparse, csv, math, statistics
from collections import defaultdict
from pathlib import Path

def summarize(rows):
    groups=defaultdict(list)
    for row in rows: groups[row.get('condition') or row['mode']].append(row)
    out=[]
    for key,items in groups.items():
        valid=[r for r in items if r['result']=='ACK' and r['stop_to_ack_ms']!='']
        xs=sorted(float(r['stop_to_ack_ms']) for r in valid)
        result=dict(condition=key,n=len(items),ack=len(xs),timeout=sum(r['result']=='TIMEOUT' for r in items),error=sum(r['result']=='ERROR' for r in items),mean_ms=round(statistics.mean(xs),3) if xs else '',p95_ms=xs[math.ceil(.95*len(xs))-1] if xs else '',max_ms=max(xs) if xs else '',boundary_crossed=sum(int(r['boundary_crossed']) for r in valid))
        for k in ('worker_cpu_ms','ai_cpu_ms'):
            vals=[float(r[k]) for r in valid if r.get(k) not in (None,'')]
            result[k+'_mean']=round(statistics.mean(vals),3) if vals else ''
        for k in ('control','sensor'):
            values=[float(r[k+'_max_ms']) for r in valid if r.get(k+'_max_ms','')!='']
            result[k+'_worst_interval_ms']=max(values) if values else ''
        out.append(result)
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output');p.add_argument('--plot');a=p.parse_args()
    with open(a.input,encoding='utf-8',newline='') as f: rows=summarize(csv.DictReader(f))
    if not rows: raise SystemExit('No trials')
    for row in rows: print(row)
    if a.output:
        with open(a.output,'x',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    if a.plot:
        import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
        valid=[r for r in rows if r['max_ms']!='']; labels=[r['condition'] for r in valid]
        if not valid: raise SystemExit('No successful ACK to plot')
        fig,ax=plt.subplots(figsize=(10,max(3,len(valid)*.8)))
        ax.barh(labels,[r['max_ms'] for r in valid],label='max');ax.scatter([r['mean_ms'] for r in valid],labels,label='mean');ax.set_xlabel('STOP request to ACK (ms)');ax.legend();fig.tight_layout();fig.savefig(a.plot,dpi=160)
if __name__=='__main__': main()
