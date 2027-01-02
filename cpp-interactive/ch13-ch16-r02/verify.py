import sys, json, re, base64, hashlib, subprocess
from pathlib import Path
mode, file=sys.argv[1:3]
s=Path(file).read_text()
d=json.loads(re.search(r'<script id="dataset" type="application/json">(.*?)</script>',s,re.S)[1])
student=mode=='student'
assert student
expected=(144,145,4372,21581)
assert len(d['concepts'])==93 and len(d['files'])==expected[0]
assert set(d['files'])==set(d['raw'])
paths=[]
for fid,f in d['files'].items():
 b=base64.b64decode(d['raw'][fid],validate=True)
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['sha'] and len(b.decode().splitlines())==f['lines']
 for role,ch,path,url in f['paths']:
  paths.append((path,f['sha']))
  if student: assert role=='S' and url=='https://github.com/silverbjin/ROS2_Executor_Lab/blob/0556d9b09a600bfb4d87df850b266ff5566dcee4/'+path
assert len(paths)==expected[1]
if student:
 allow={tuple(t) for t in json.loads(Path(__file__).with_name('public_allowlist.json').read_text())}
 assert set(paths)==allow
 assert not any(w in s for w in ('Executor_'+'Instructor','강'+'사용','/SOL'+'UTION/'))
 if '--git' in sys.argv:
  for path,sha in allow:
   assert subprocess.check_output(['git','rev-parse','0556d9b09a600bfb4d87df850b266ff5566dcee4:'+path],text=True).strip()==sha
relations=ranges=0
for c in d['concepts']:
 for fid,rs in c['rows']:
  relations+=1; ranges+=len(rs)
  for a,b in rs: assert 1<=a<=b<=d['files'][fid]['lines']
assert (relations,ranges)==expected[2:]
print('PASS', mode, expected)
