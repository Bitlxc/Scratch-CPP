from tests.runner import command
"""Stage 95: verify adjacent-literal support and capture the pinned upstream blocker."""
from pathlib import Path
import json,hashlib,subprocess,sys,tempfile,os
R=Path(__file__).resolve().parents[1];O=R/'out/stage95';O.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 with tempfile.TemporaryDirectory(dir=O) as td:
  env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
  for s in ['build_scratch_vm.py','scratch_literals95_test.py','scratch_clistats95_probe.py']:
   print('RUN',s,flush=True);subprocess.run(command(s),cwd=R,env=env,check=True,timeout=600)
 h=sha(R/'ScratchVM.sb3');lit=json.loads((R/'out/literals95/acceptance.json').read_bytes());cl=json.loads((R/'out/clistats95/probe.json').read_bytes())
 assert lit['passed'] and lit['sb3']==h and lit['cases']==26 and len(lit['rejections'])==8 and all(x['preserved'] for x in lit['rejections']) and lit['expected_matches'] and lit['vm'][4:]==[0,0] and lit['cross_unit']['matched'] and lit['cross_unit']['windows']==0 and lit['cross_unit']['vm'][4:]==[0,0]
 assert cl['sb3']==h and cl['repo']=='dpmcmlxxvi/clistats' and cl['license']=='MIT' and cl['first_failure']['diagnostic']=='clistats: Token 468 「ostream」: 不支持的标准类成员 · 行 165 列 10'
 report={'stage':'95','passed':True,'compiler_sb3':h,'implemented_acceptance':{'feature':'raw and adjacent literals, hex escapes','rejections':len(lit['rejections']),'cases':lit['cases'],'source_bytes':lit['source_bytes'],'cross_unit_string_return':lit['cross_unit']['matched'],'cross_unit_exe_sha256':lit['cross_unit']['image'],'exe_sha256':lit['image'],'windows_exit':lit['windows'],'vm_exit':lit['vm'][1],'native_matches_vm':lit['expected_matches'],'allocations':lit['vm'][4],'handles':lit['vm'][5],'stdout_sha256':lit['expected_sha256']},'upstream_challenge':{'repo':cl['repo'],'commit':cl['commit'],'license':cl['license'],'source_sha256':cl['source'],'supported':False,'first_blocker':cl['first_failure']['diagnostic'],'unmodified':True},'limitations':['clistats is not yet supported; see the first diagnostic in the probe report.','CsvScout uses vector<vector<string>> and several additional library/exception semantics; it is not yet supported.']}
 (O/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
