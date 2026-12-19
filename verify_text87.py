"""Run the local Scratch project acceptance suites sequentially, without a checkout or network."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
out=root/'out/text87';out.mkdir(exist_ok=True,parents=True)
summary=out/'acceptance.json'
state=dict(passed=False,suites={})
def save():summary.write_text(json.dumps(state,indent=2),encoding='utf8')
save()
with tempfile.TemporaryDirectory(dir=out) as temp:
 env=dict(os.environ,TEMP=temp,TMP=temp,TMPDIR=temp)
 for script,folder in [('build_scratch_vm.py',None),('scratch_text87_test.py','text87'),('scratch_echo86_test.py','echo86'),('scratch_file85_test.py','file85'),('scratch_argv84_test.py','argv84'),('scratch_bootstrap78_test.py','bootstrap78')]:
  print('Running',script,flush=True)
  subprocess.run([sys.executable,'-X','utf8',script],cwd=root,env=env,check=True)
  if folder is None:state['sb3']=hashlib.sha256((root/'ScratchVM.sb3').read_bytes()).hexdigest()
  else:
   report=json.loads((root/'out'/folder/'report.json').read_bytes());assert report['sb3']==state['sb3']
   if folder=='bootstrap78':
    assert report['passed'] and report['fixed_point'] and report['matches_windows'] and report['smoke']['output']=='OK'
    state['suites'][folder]={k:report[k] for k in ['fixed_point','matches_windows','smoke']}
   else:
    assert len(report['cases'])==report['passed']>0
    state['suites'][folder]=report['passed']
   if folder=='text87':
    sources=json.loads((root/'examples/text87/sources.json').read_bytes())
    for name,src in sources.items():
     case=next(c for c in report['cases'] if c['label']==name+'-main')
     assert case['files']['source_sha256']==src['sha256']
     assert case['files']['exe_sha256']==hashlib.sha256((out/(name+'.exe')).read_bytes()).hexdigest()
  save()
state['passed']=True;save();print(state)
