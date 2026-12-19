from tests.runner import command
from pathlib import Path
import json,hashlib
from tests.scratch_multi88_test import ROOT,OUT
from tests.scratch_todo88_test import OUT as TODO
import subprocess,sys,os,tempfile

def main():
 report={'passed':False,'tests':{}};target=OUT/'acceptance.json'
 def save():target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 save()
 with tempfile.TemporaryDirectory(dir=OUT) as temp:
  env=dict(os.environ,TEMP=temp,TMP=temp,TMPDIR=temp)
  for script,output in [('build_scratch_vm.py',None),('scratch_write88_test.py',None),('scratch_multi88_test.py',OUT/'report.json'),('scratch_records88_test.py',OUT/'records.json'),('scratch_todo88_test.py',TODO/'report.json')]:
   print('Running',script,flush=True);subprocess.run(command(script),cwd=ROOT,check=True,env=env)
   if script=='build_scratch_vm.py':report['sb3']=hashlib.sha256((ROOT/'ScratchVM.sb3').read_bytes()).hexdigest()
   if output:
    case=json.loads(output.read_bytes());assert case['sb3']==report['sb3'] and case['passed'] and all(t['passed'] for t in case['cases'])
    report['tests'][script]=dict(commands=len(case['cases']),runs=len(case.get('runs',[])))
    if 'runs' in case:
     assert len(case['runs'])>=8 and all(t['passed'] for t in case['runs']) and case['image']==hashlib.sha256((TODO/'Todo.exe').read_bytes()).hexdigest()
     report['image']=case['image']
   save()
 report['passed']=True;save();print(report)
if __name__=='__main__':main()
