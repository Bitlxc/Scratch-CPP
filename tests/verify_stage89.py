from tests.runner import command
"""Build once and validate the version used by every stage 89 suite."""
from pathlib import Path
import json,tempfile,subprocess,sys,os,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'out/todo89';OUT.mkdir(parents=True,exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 result={'passed':False,'suites':{}};target=OUT/'acceptance.json'
 def save():target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 save()
 with tempfile.TemporaryDirectory(dir=OUT) as tmp:
  env=dict(os.environ,TEMP=tmp,TMP=tmp,TMPDIR=tmp)
  def execute(script):
   print('Running',script,flush=True);subprocess.run(command(script),cwd=ROOT,env=env,check=True)
  execute('build_scratch_vm.py');result['sb3']=digest(ROOT/'ScratchVM.sb3');save()
  for script,report,minimum in [('scratch_vectors89_test.py','vectors',11),('scratch_files89_test.py','streams',2),('scratch_literals89_test.py','literals',7),('scratch_strings89_test.py','strings',14),('scratch_iterators89_test.py','iterators',15),('scratch_todo89_test.py','compile',2),('scratch_todo89_run.py','runtime',11)]:
   execute(script);data=json.loads((OUT/(report+'.json')).read_bytes());assert data['sb3']==result['sb3']==digest(ROOT/'ScratchVM.sb3')
   rows=data['runs'] if report=='runtime' else data['cases'];assert data['compiled' if report=='compile' else 'passed'] and len(rows)>=minimum and all(x['passed'] for x in rows),report
   result['suites'][report]=len(rows)
   if report=='runtime':
    assert data['image']==digest(OUT/'TodoPlus.exe');result['image']=data['image']
    for r in rows:assert r['windows']==0 and r['vm'][0:2]==['exited',0] and r['vm'][3:6]==['',0,0] and r['vm_file']==r['native_file']==r['expected_file']
   save()
  execute('scratch_exit89_test.py')
  errors=json.loads((OUT/'errors.json').read_bytes());assert errors['sb3']==result['sb3'] and errors['passed'] and len(errors['cases'])>=7
  result['error_exits']=len(errors['cases']);save()
  execute('scratch_remove89_probe.py');issue=json.loads((OUT/'remove-one.json').read_bytes());assert issue['image']==result['image'] and issue['sb3']==result['sb3']
  assert issue['original_preserved'] and issue['windows']==3 and issue['vm'][:3]==['exited',3,''] and issue['vm'][4]==0 and not issue['functional']
  result['known_limitations']={'single_task_removal':issue};result['passed']=True;save();print('Stage 89 supported suites passed:',result['suites'],'Single task removal:',issue['functional'])
if __name__=='__main__':main()
