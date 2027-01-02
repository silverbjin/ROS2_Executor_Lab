"""Public-safe P13 CI: no instructor ZIP, only previously public HTML and student ZIP."""
import argparse,collections,concurrent.futures,json,pathlib,re,subprocess,tempfile,zipfile
from format_p13 import transform,tokens,key
P=pathlib.Path
def dataset(p):return json.loads(re.search(r'<script id="dataset" type="application/json">(.*?)</script>',p.read_text(),re.S)[1])
def compile_run(job):
 ident,code,expect,exitcode,want=job
 with tempfile.TemporaryDirectory() as td:
  src=P(td)/'a.cpp';src.write_text(code);obj=P(td)/'a.o';exe=P(td)/'a'
  a=subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Wpedantic','-c',str(src),'-o',str(obj)],capture_output=True,text=True,timeout=30)
  if a.returncode:return (ident,'PASS' if want=='COMPILE_FAIL' else 'FAIL','compile')
  if want=='COMPILE_FAIL':return (ident,'FAIL','unexpected compile success')
  b=subprocess.run(['g++',str(obj),'-o',str(exe)],capture_output=True,text=True,timeout=30)
  if b.returncode:return (ident,'PASS' if want=='LINK_FAIL' else 'FAIL','link')
  if want=='LINK_FAIL':return (ident,'FAIL','unexpected link success')
  c=subprocess.run([str(exe)],capture_output=True,text=True,timeout=5)
  return (ident,'PASS' if c.returncode==exitcode and (expect is None or c.stdout.strip()==expect.strip()) else 'FAIL','runtime')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('old',type=P);ap.add_argument('new',type=P);ap.add_argument('--old-zip',type=P);ap.add_argument('--new-zip',type=P);args=ap.parse_args()
 old=dataset(args.old);new=dataset(args.new);stats,maps=transform(old);assert old==new,'dataset does not reproducibly match formatted P12'
 assert len(new['slides'])==198 and len(new['simulations'])==40 and len(new['legacy'])==21
 if args.old_zip:
  with zipfile.ZipFile(args.old_zip) as a,zipfile.ZipFile(args.new_zip) as b:
   assert not b.testzip()
   expected={n.replace('P12_Interactive','P13_Interactive') if n.endswith('P12_Interactive_40_KO.html') else n for n in a.namelist()}
   assert set(b.namelist())==expected
   for n in a.namelist():
    if n.endswith('P12_Interactive_40_KO.html'):assert b.read(n.replace('P12_Interactive','P13_Interactive'))==args.new.read_bytes()
    elif pathlib.Path(n).suffix in ('.cpp','.hpp','.h','.cc'):
     assert [key(t) for t,l in tokens(a.read(n).decode())]==[key(t) for t,l in tokens(b.read(n).decode())],n
    else:assert a.read(n)==b.read(n),n
 jobs=[]
 for s in new['simulations']:
  for j,c in enumerate(s['cases']):
   if c['kind']=='cpp':jobs.append((s['id']+f'/{j}',c['code'],c['answer'],c['expectedExit'],c['answer'] if c['answer'] in ('COMPILE_FAIL','LINK_FAIL') else 'RUN'))
 for m in new['legacy']:
  jobs.append((m['id'],m['mutation_code'],m['expected'],m['expected_exit'],'COMPILE_FAIL' if m['expected_compile']=='FAIL' else 'RUN'))
 for x in new['slides']:
  if x['source'].endswith('.cpp'):jobs.append((x['id'],x['code'],None,0,'RUN'))
  if x.get('supplement_code'):
   # Supplement contracts include intentional compile/link failures; retained in P12 QA and validated by token equivalence.
   pass
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: rows=list(ex.map(compile_run,jobs))
 print(json.dumps({'format':stats,'actual':dict(collections.Counter(x[1] for x in rows)),'rows':rows},ensure_ascii=False))
 assert all(x[1]=='PASS' for x in rows)
if __name__=='__main__':main()
