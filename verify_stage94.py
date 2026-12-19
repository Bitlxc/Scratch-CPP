import json,hashlib,pathlib,subprocess,sys,tempfile,os
R=pathlib.Path(__file__).resolve().parent;O=R/'out/heap94'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if '--validate-only' not in sys.argv:
  with tempfile.TemporaryDirectory(dir=O) as td:
   env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
   for s in ['build_scratch_vm.py','scratch_heap94_test.py','scratch_live94_test.py','scratch_diff93_test.py','scratch_argv84_test.py','verify_stage89.py','scratch_todo88_test.py']:
    print('RUN',s,flush=True)
    try:subprocess.run([sys.executable,'-X','utf8',s],cwd=R,env=env,check=True,timeout=500)
    except subprocess.CalledProcessError:
     if s!='scratch_diff93_test.py':raise
     failed=json.loads((R/'out/diff93/report.json').read_bytes());diag=str(failed.get('builds',[]))
     if 'Failed to fetch' not in diag:raise
     print('Retrying one transient local preview fetch failure with a fresh temp profile',flush=True)
     with tempfile.TemporaryDirectory(dir=O) as retry:
      clean=dict(os.environ,TEMP=retry,TMP=retry,TMPDIR=retry)
      subprocess.run([sys.executable,'-X','utf8',s],cwd=R,env=clean,check=True,timeout=500)
 h=sha(R/'ScratchVM.sb3');checks={}
 def get(path):
  d=json.loads((R/'out'/path).read_bytes());assert d['passed'] and d['sb3']==h,(path,d.get('sb3'),h);return d
 d=get('heap94/report.json');base=json.loads((R/'out/heap94/before.json').read_bytes());assert len(d['cases'])==len(base['cases'])==4 and [(c['name'],c['source'],c['image']) for c in d['cases']]==[(c['name'],c['source'],c['image']) for c in base['cases']];assert all(any(r['free']>0 and r['freeBytes']>0 for r in old['runs']) and len(c['runs'])==3 and all(r['correct'] and r['free']==r['zero']==r['freeBytes']==0 and r['heap']==1048576 for r in c['runs']) for c,old in zip(d['cases'],base['cases']));checks['heap_runs']=12
 d=get('heap94/live.json');assert len(d['barriers'])==7 and d['output_sha256'];checks['live_barriers']=7
 d=get('diff93/report.json');assert sum(x['n'] for x in d['runs'])==512;checks['differential_ops']=512
 d=get('argv84/report.json');assert d['passed']==16;checks['argv_cases']=16
 d=get('todo89/acceptance.json');assert d['passed'] and d['suites']['compile']==2;checks['todo89_suites']=d['suites']
 d=get('todo89/runtime.json');assert len(d['runs'])==11 and all(c['passed'] for c in d['runs']);checks['todo89_runtime']=11
 d=get('todo88/report.json');assert d['passed'] and len(d['runs'])==8 and all(c['passed'] for c in d['runs']);checks['todo88_runtime']=8
 state={'passed':True,'sb3':h,'tests':checks,'images':{x:sha(R/'out'/x) for x in ['todo88/Todo.exe','todo89/TodoPlus.exe','diff93/Rows.exe']},'reports':{x:sha(R/'out'/x) for x in ['heap94/report.json','heap94/live.json','diff93/report.json','argv84/report.json','todo89/acceptance.json','todo89/runtime.json','todo88/report.json']}}
 (O/'acceptance.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(state,ensure_ascii=False,indent=2))
if __name__=='__main__':main()



