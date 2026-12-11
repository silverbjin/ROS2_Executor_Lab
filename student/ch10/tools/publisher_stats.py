"""Read a stopped B01 publisher trace, independent of CLI receive rate."""
import json, pathlib, statistics, sys
rows=[json.loads(s) for s in pathlib.Path(sys.argv[1]).read_text().splitlines()]
p=[r for r in rows if r['event']=='publish_after']
assert len({(r['run_id'],r['pid']) for r in p})==1, 'mixed execution'
assert len(p)>=180, 'collect at least 180 publish returns'
assert all(r['linear']==[.2,0.,0.] and r['angular']==[0.,0.,.1] for r in p), 'payload'
intervals=[(b['ns']-a['ns'])/1e6 for a,b in zip(p,p[1:])]
assert min(intervals)>0, 'nonmonotonic'
hz=(len(p)-1)/((p[-1]['ns']-p[0]['ns'])/1e9)
print(json.dumps(dict(count=len(p),elapsed_s=(p[-1]['ns']-p[0]['ns'])/1e9,publish_hz=hz,median_interval_ms=statistics.median(intervals),pass_=18<=hz<=22)))
sys.exit(0 if 18<=hz<=22 else 1)
