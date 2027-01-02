#!/usr/bin/env python3
"""P13: apply clang-format to known C++ fields only; retain original token sequence."""
import argparse, collections, functools, json, pathlib, re, subprocess, hashlib
P=pathlib.Path
STYLE={'BasedOnStyle':'LLVM','IndentWidth':4,'TabWidth':4,'UseTab':'Never','ColumnLimit':100,'AllowShortFunctionsOnASingleLine':'None','AllowShortBlocksOnASingleLine':'Never','AllowShortIfStatementsOnASingleLine':'Never','AllowShortLoopsOnASingleLine':False,'AllowShortLambdasOnASingleLine':'None','BreakBeforeBraces':'Attach','SeparateDefinitionBlocks':'Always','SortIncludes':'Never','ReflowComments':False,'BreakStringLiterals':False,'FixNamespaceComments':False,'InsertBraces':False,'RemoveBracesLLVM':False,'QualifierAlignment':'Leave','SpaceBeforeParens':'ControlStatements','PointerAlignment':'Left','DerivePointerAlignment':False,'IndentAccessModifiers':False,'AccessModifierOffset':-4}
# Tokenize comments, complete literal strings, identifiers, numbers, punctuation.
TOKEN=re.compile(r'//[^\r\n]*|/\*[\s\S]*?\*/|(?:u8|u|U|L)?R"([^ ()\\]*)\([\s\S]*?\)\1"|(?:u8|u|U|L)?(?:"(?:\\[\s\S]|[^"\\])*"|\'(?:\\[\s\S]|[^\'\\])*\')|[A-Za-z_][A-Za-z_0-9]*|[0-9][A-Za-z_0-9.]*|::|->\*|->|<<=|>>=|<<|>>|\+\+|--|&&|\|\||==|!=|<=|>=|\+=|-=|\*=|/=|%=|&=|\|=|\^=|\.\.\.|##|[^\s]')
def tokens(s):return [(m.group(),s.count('\n',0,m.start())+1) for m in TOKEN.finditer(s)]
def key(t):
 # clang-format may add a space after //; comments must otherwise stay intact.
 return t if not t.startswith('//') else '//'+t[2:].strip()
@functools.lru_cache(maxsize=None)
def fmt(s):
 if not s.strip():return s,{}
 f=subprocess.run(['clang-format','--assume-filename=example.cpp','--style='+json.dumps(STYLE)],input=s,text=True,capture_output=True,check=True).stdout
 a,b=tokens(s),tokens(f)
 if [key(t) for t,l in a]!=[key(t) for t,l in b]:raise ValueError('token mismatch: '+repr(s[:200]))
 # Reject preprocessor directive changes beyond whitespace (macro continuations are preserved).
 pp=lambda v:[re.sub(r'[ \t]+','',x) for x in v.splitlines() if x.lstrip().startswith('#')]
 if pp(s)!=pp(f):raise ValueError('preprocessor directive mismatch')
 mp=collections.defaultdict(set)
 for (_,l),(t,k) in zip(a,b):mp[l].add(k)
 return f,{l:sorted(v) for l,v in mp.items()}
def anchor(sid,step,old,formatted,mp):
 l=step['line']; lines=mp.get(l)
 if not lines:raise ValueError((sid,step))
 why=step['why']; src=formatted.splitlines()
 # Select the relevant statement where the original line held several statements.
 patterns=[]
 if sid=='SIM21':
  patterns=['T a, b'] if '먼저' in why else ['B()'] if 'b 다음' in why else ['std::cout'] if '본문' in why else ['B x']
 elif sid=='SIM12':patterns=['for ('] if why=='종료' else ['sum +=']
 elif sid=='SIM26':patterns=['}'] if '범위 끝' in why else ['std::cout']
 elif sid=='SIM22':patterns=['std::cout'] if '다음 문장' in why or '소멸' in why or '종료' in why else ['T x'] if '범위' in why else ['std::cout']
 elif sid in ('SIM17','SIM20','SIM23','SIM27','SIM30','SIM31'):
  if any(k in why for k in ['출력','복귀','상태 확인','원본 유지','원본 변경','getter','유지','결과','접근 불가']):patterns=['std::cout']
  elif sid=='SIM17' and '인수' in why:patterns=['square(']
  elif sid=='SIM20' and '독립 객체' in why:patterns=['Box a, b']
  elif sid=='SIM23' and '호출' in why:patterns=['inc(n)']
  elif sid=='SIM27' and '초기 상태' in why:patterns=['Box b']
  elif sid in ('SIM30','SIM31') and any(k in why for k in ['별칭','슬라이싱','파생 부분','파생 객체']):patterns=['B& b','B b']
 if not patterns:patterns=['return ','std::cout','++','--'] if len(lines)>1 else []
 for p in patterns:
  for n in lines:
   if p in src[n-1]:return n
 return next((n for n in lines if src[n-1].strip() not in ('{','}','};')), lines[0])
def transform(d):
 stats=collections.Counter(); maps=[]
 def code(obj,k):
  if obj.get(k):
   old=obj[k]; obj[k],mp=fmt(old);stats['code_fields']+=1;stats['changed_fields']+=old!=obj[k];return mp
 for s in d['simulations']:
  for j,c in enumerate(s['cases']):
   if c['kind']=='cpp':
    old=c['code']; mp=code(c,'code')
    for t in c['steps']:
     oldline=t['line'];t['line']=anchor(s['id'],t,old,c['code'],mp)
     maps.append({'sim':s['id'],'case':j,'before':oldline,'after':t['line'],'candidates':mp[oldline]})
     stats['trace_steps']+=1
  for x in s['related']:
   if x['source'].endswith('.cpp'):code(x,'code')
   if x.get('supplement_code'):code(x,'supplement_code')
 for x in d['slides']:
  if x['source'].endswith('.cpp'):code(x,'code')
  if x.get('supplement_code'):code(x,'supplement_code')
 for x in d['legacy']:
  for k in ['baseline_code','mutation_code']:code(x,k)
 return dict(stats),maps
def main():
 ap=argparse.ArgumentParser();ap.add_argument('html',type=P);ap.add_argument('output',type=P);ap.add_argument('--root',type=P);args=ap.parse_args();s=args.html.read_text()
 m=re.search(r'(<script id="dataset" type="application/json">)(.*?)(</script>)',s,re.S)
 d=json.loads(m[2]);stats,maps=transform(d)
 s=s[:m.start(2)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(2):]
 # Version labels only; keep P12 evidence and existing storage namespace for user records.
 s=s.replace('C++ Programming | P12 인터랙티브 실습','C++ Programming | P13 인터랙티브 실습')
 args.output.write_text(s)
 if args.root:
  root=args.root
  for p in sorted(root.rglob('*')):
   if p.suffix in ('.cpp','.hpp','.h','.cc') and p.is_file():
    old=p.read_text();new,_=fmt(old);p.write_text(new);stats['source_files']=stats.get('source_files',0)+1
  if (root/'src/data.json').exists():
   (root/'src/data.json').write_text(json.dumps(d,ensure_ascii=False))
   (root/'src/app.html').write_text((root/'src/app.html').read_text().replace('C++ Programming | P12 인터랙티브 실습','C++ Programming | P13 인터랙티브 실습'))
 print(json.dumps({'stats':stats,'unique_cpp':fmt.cache_info().currsize,'trace_map':maps},ensure_ascii=False))
if __name__=='__main__':main()
