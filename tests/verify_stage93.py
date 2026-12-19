from tests.runner import command
from pathlib import Path
import hashlib,json,sys,os,tempfile,subprocess
root=Path(__file__).resolve().parents[1];out=root/'out/diff93';out.mkdir(parents=True,exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 state={'passed':False,'tests':{}};target=out/'acceptance.json'
 def save():target.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 save()
 with tempfile.TemporaryDirectory(dir=out) as tmp:
  env=dict(os.environ,TEMP=tmp,TMP=tmp,TMPDIR=tmp)
  for script,report in [('build_scratch_vm.py',None),('scratch_exit93_test.py','lifetime.json'),('scratch_diff93_test.py','report.json')]:
   subprocess.run(command(script),cwd=root,env=env,check=True)
   if not report:state['sb3']=digest(root/'ScratchVM.sb3');continue
   obj=json.loads((out/report).read_bytes());assert obj['passed'] and obj['sb3']==state['sb3']==digest(root/'ScratchVM.sb3')
   if 'cases' in obj:
    assert len(obj['cases'])==6 and all(c['passed'] and c['vm'][4:6]==[0,0] for c in obj['cases']);state['tests']['lifetime']=6
   else:
    assert len(obj['runs'])>=8 and all(c['passed'] and c['vm']==c['native']==c['expected'] and c['alloc']==c['handles']==0 for c in obj['runs'])
    assert obj['image']==digest(out/'Rows.exe');state['tests']['operations']=sum(x['n'] for x in obj['runs']);state['image']=obj['image']
   save()
 state['passed']=True;save();print(state)
if __name__=='__main__':main()
