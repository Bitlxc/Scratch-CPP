from tests.runner import command
"""A resumable, hash-checked acceptance run. Never mix builds or stale output reports."""
import hashlib, json, os, sys, subprocess, tempfile, time, argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'out/acceptance92';OUT.mkdir(exist_ok=True,parents=True)
SB3=ROOT/'ScratchVM.sb3'
SUITES=[('overloads','scratch_overload92_test.py','abi92/report.json'),('abi','scratch_abi91_test.py','abi91/report.json'),('strings','scratch_strings90_test.py','strings90/report.json'),('todo89','verify_stage89.py','todo89/acceptance.json'),('multi88','verify_multi88.py','multi88/acceptance.json'),('legacy','verify_text87.py','text87/acceptance.json'),('member100','scratch_member100_test.py','member100/report.json'),('initializers99','scratch_initializers99_test.py','initializers99/report.json'),('streams98','scratch_streams98_test.py','streams98/report.json'),('nested97','scratch_nested97_test.py','nested97/report.json'),('static96','scratch_static96_test.py','static96/report.json'),('stage95','verify_stage95.py','stage95/acceptance.json'),('heap94','verify_stage94.py','heap94/acceptance.json')]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fingerprint():
 files=[p for pat in ('*.py','*.blocks','*.js') for p in ROOT.glob(pat)]
 for package in ('compiler','tests','vm'):
  files.extend(p for p in (ROOT/package).rglob('*') if p.suffix in ('.py','.blocks'))
 for folder in ('clistats95','todo88','todo89','coff','cli88','text87','echo86','file85','argv84'):
  files.extend(p for p in (ROOT/'examples'/folder).rglob('*') if p.is_file())
 files.append(ROOT/'bootstrap.cpp')
 return hashlib.sha256(json.dumps({p.relative_to(ROOT).as_posix():digest(p) for p in sorted(set(files))},sort_keys=True).encode()).hexdigest()
def evidence(key,report,version):
 obj=json.loads(report.read_bytes());assert obj['passed'] and obj.get('sb3',obj.get('compiler_sb3',obj.get('compiler',{}).get('sb3')))==version and digest(SB3)==version,key
 paths=[report];stats={}
 if key=='overloads':
  assert len(obj['cases'])>=6 and len(obj['runtime'])>=8 and all(x['passed'] for x in obj['cases']+obj['runtime']);stats={'compile':len(obj['cases']),'runs':len(obj['runtime'])}
 elif key=='abi':
  pos=[x for x in obj['links'] if x['client']==x['impl']];neg=[x for x in obj['links'] if x['client']!=x['impl']]
  assert obj['distinct']==6 and len(pos)==6 and len(neg)==12 and all(x['actual']['passed'] for x in pos+neg) and all(x['actual']['previous_exe_preserved'] for x in neg) and obj['conflict']['passed'];stats={'linked':6,'rejected':12,'conflict':1}
 elif key=='strings':
  assert len(obj['cases'])>=19 and all(x['passed'] and x['vm'][2]==x['stdout']==x['expected'] and x['vm'][4:6]==[0,0] for x in obj['cases']);stats={'runs':len(obj['cases'])}
 elif key=='member100':
  run,*reject,relink=obj['cases'];exe=ROOT/'out/member100/Sink100.exe';paths.append(exe)
  assert digest(exe)==obj['image']==run['sha256']==relink['sha256']==obj['source_free_relink']
  assert set(obj['objects'])=={'main','lib'} and relink['command']=='objlink main lib'
  assert all(row['passed'] and row['windows']==0 and row['vm']==['exited',0,run['stdout'],'',0,0] for row in (run,relink))
  assert len(reject)==2 and all(row['passed'] and row['previous_exe_preserved'] for row in reject)
  stats={'rejections':len(reject),'stdout':run['stdout'],'relinked':True}
 elif key=='initializers99':
  run,*reject=obj['cases'];exe=ROOT/'out/initializers99/Guard99.exe';paths.append(exe)
  assert digest(exe)==obj['image']==run['sha256'] and run['passed'] and run['windows']==0
  assert run['vm']==['exited',0,run['stdout'],'',0,0] and run['stdout'].splitlines()==['8:9:1:0','0:1:0:0','drop 0','drop 4','7','6:7:1:0','0:1:0:0','drop 0','drop 3','2']
  assert len(reject)==4 and all(r['passed'] and r['previous_exe_preserved'] for r in reject)
  stats={'rejections':len(reject),'stdout':run['stdout']}
 elif key=='streams98':
  run,*reject=obj['cases'];exe=ROOT/'out/streams98/Streams98.exe';paths.append(exe)
  assert digest(exe)==obj['image']==run['sha256'] and run['passed'] and run['windows']==0
  assert run['vm'][0:2]==['exited',0] and run['vm'][3:]==['',0,0] and run['vm_stderr']==run['stderr'] and run['stderr'] and run['stdout']
  assert len(reject)==3 and all(r['passed'] and r['previous_exe_preserved'] for r in reject)
  stats={'rejections':len(reject),'stdout':run['stdout'],'stderr':run['stderr']}
 elif key=='nested97':
  run,*reject=obj['cases'];exe=ROOT/'out/nested97/Nested97.exe';paths.append(exe)
  assert digest(exe)==obj['image']==run['sha256'] and run['passed'] and run['windows']==0
  assert run['vm']==['exited',0,run['stdout'],'',0,0] and set(obj['objects'])=={'main','lib'}
  assert len(reject)==6 and all(r['passed'] and r['previous_exe_preserved'] for r in reject)
  stats={'objects':2,'rejections':len(reject),'stdout':run['stdout']}
 elif key=='static96':
  run,*reject=obj['cases'];exe=ROOT/'out/static96/Static96.exe';paths.append(exe)
  assert digest(exe)==obj['image']==run['sha256'] and run['passed'] and run['windows']==0
  assert run['vm']==['exited',0,run['stdout'],'',0,0] and set(obj['objects'])=={'main','lib'}
  assert len(reject)==4 and all(r['passed'] and r['previous_exe_preserved'] for r in reject)
  stats={'objects':2,'rejections':len(reject),'stdout':run['stdout']}
 elif key=='stage95':
  impl=obj['implemented_acceptance'];up=obj['upstream_challenge'];assert obj['passed'] and impl['cases']==26 and impl['rejections']==8 and impl['native_matches_vm'] and impl['windows_exit']==impl['vm_exit']==0 and impl['allocations']==impl['handles']==0 and impl['cross_unit_string_return'] and up['supported'] is False and up['unmodified'] and up['license']=='MIT';stats={'literal_cases':impl['cases'],'rejections':impl['rejections'],'source_bytes':impl['source_bytes'],'cross_unit_string_return':True,'clistats_supported':False,'blocker':up['first_blocker']};exe=ROOT/'out/literals95/Adjacent.exe';paths.append(exe);assert digest(exe)==impl['exe_sha256'];cross=ROOT/'out/literals95/CrossUnit.exe';paths.append(cross);assert digest(cross)==impl['cross_unit_exe_sha256'];paths.extend([ROOT/'out/clistats95/probe.json',ROOT/'out/literals95/acceptance.json'])
 elif key=='heap94':
  paths.extend(ROOT/'out'/n for n in ('todo88/Todo.exe','todo89/TodoPlus.exe','diff93/Rows.exe'))
  assert obj['passed'] and obj['tests']['heap_runs']==12 and obj['tests']['live_barriers']==7 and obj['tests']['differential_ops']==512 and obj['tests']['argv_cases']==16 and obj['tests']['todo88_runtime']==8 and obj['tests']['todo89_runtime']==11;stats=obj['tests']
 elif key in ('todo89','multi88'):
  name='todo89/TodoPlus.exe' if key=='todo89' else 'todo88/Todo.exe';path=ROOT/'out'/name;assert digest(path)==obj['image'];paths.append(path)
  if key=='todo89':
   stats=dict(obj['suites']);stats['errors']=obj['error_exits'];assert stats['runtime']>=11 and stats['errors']>=7
   paths.extend(ROOT/'out/todo89'/(n+'.json') for n in list(obj['suites'])+['remove-one','errors']);paths.extend(ROOT/'out/todo89'/(n+'.obj') for n in ('main','todoFn'))
  else:
   stats=obj['tests'];paths.extend(ROOT/'out'/n for n in ('multi88/report.json','multi88/records.json','todo88/report.json','todo88/main.obj','todo88/task.obj'))
 else:
  stats=obj['suites'];boot=stats['bootstrap78'];assert boot['fixed_point'] and boot['matches_windows'] and boot['smoke']['output']=='OK'
  paths.extend(ROOT/'out'/name/'report.json' for name in ('text87','echo86','file85','argv84','bootstrap78'))
 for p in paths:
  if p.suffix=='.json':
   proof=json.loads(p.read_bytes());actual=proof.get('sb3',proof.get('compiler_sb3',proof.get('compiler',{}).get('sb3')))
   assert actual==version,str(p)
 return {'summary':stats,'files':{p.relative_to(ROOT).as_posix():digest(p) for p in paths}}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--resume',action='store_true');opts=parser.parse_args()
 statefile=OUT/'progress.json';before=fingerprint()
 def save():
  tmp=statefile.with_suffix('.new');tmp.write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf8');tmp.replace(statefile)
 with tempfile.TemporaryDirectory(dir=OUT) as td:
  env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
  def call(script):
   print('Run',script,flush=True)
   logpath=OUT/(script+'.log')
   try:
    with logpath.open('w',encoding='utf8') as log:subprocess.run(command(script),cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=750)
   except subprocess.CalledProcessError:
    if 'Failed to fetch' not in logpath.read_text(encoding='utf8',errors='replace'):raise
    print('Retry once after transient local browser fetch failure',script,flush=True)
    with tempfile.TemporaryDirectory(dir=OUT) as retry:
     clean=dict(os.environ,TEMP=retry,TMP=retry,TMPDIR=retry)
     with logpath.open('w',encoding='utf8') as log:subprocess.run(command(script),cwd=ROOT,env=clean,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=750)
  call('build_scratch_vm.py');version=digest(SB3);state={'sb3':version,'sources':before,'passed':False,'suites':{}}
  if opts.resume and statefile.exists():
   prev=json.loads(statefile.read_bytes())
   if prev.get('sb3')==version and prev.get('sources')==before:state['suites']=prev['suites']
  save()
  for key,script,file in SUITES:
   report=ROOT/'out'/file;old=state['suites'].get(key)
   if old:
    try:
     if old['proof']==evidence(key,report,version):print('Verified saved result',key,flush=True);continue
    except (OSError,KeyError,ValueError,AssertionError):pass
   state['current']=key;state['suites'].pop(key,None);save();start=time.monotonic();call(script)
   proof=evidence(key,report,version);assert fingerprint()==before,'source files changed while running'
   state['suites'][key]={'seconds':round(time.monotonic()-start,2),'proof':proof};save();print(key,'passed',flush=True)
  for key,_,file in SUITES:assert state['suites'][key]['proof']==evidence(key,ROOT/'out'/file,version)
  assert fingerprint()==before and digest(SB3)==version;state['passed']=True;state.pop('current',None);save();print('Verified all suites',version,flush=True)
if __name__=='__main__':main()
