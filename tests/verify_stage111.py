"""Run stage 111 on the pinned, independently compiled 7-Zip object."""
import json,sys,subprocess
from tests.scratch_conversion111_test import driver,OUT,OBJ
from tests.scratch_multi88_test import ROOT,sha


def accept():
    h=sha((ROOT/'ScratchVM.sb3').read_bytes())
    obj=json.loads((OBJ/'report.json').read_bytes())
    r=json.loads((OUT/'conversion.json').read_bytes())
    assert r['sb3']==obj['sb3']==h and r['passed'] and obj['complete']
    entry=obj['units']['StringToInt']
    assert entry['compiled'] and entry['details']['sha256']==r['object']==sha((OBJ/entry['object']).read_bytes())
    assert r['image']==sha((OUT/'StringToInt111.exe').read_bytes())
    _,cases,expected=driver();assert len(cases)==44 and cases==r['tests']
    row=r['runs'][-1]
    assert row['command']=='objlink driver CPP/Common/StringToInt' and row['sha256']==r['image'] and row['passed']
    assert row['windows']==0 and row['stdout']==expected and row['vm']==['exited',0,expected,'',0,0]
    for f in ('stage108/report.json','stage110/report.json'):
        suite=json.loads((ROOT/'out'/f).read_bytes());assert suite['passed'] and suite['sb3']==h
    report=dict(passed=True,sb3=h,commit=r['commit'],source=r['source'],object=r['object'],image=r['image'],source_free_link=True,upstream_cases=sum(x['function']!='condition' for x in cases),conditions=4,objects=obj['count'],exports=r['exports'],vm_exit=row['vm'][1],windows_exit=row['windows'],allocations=row['vm'][4],handles=row['vm'][5])
    (OUT/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',report,flush=True)
    return report


def main():
    for cmd in [['build_scratch_vm.py']]+[['-m','tests.'+m] for m in ['objects_7zr','scratch_conversion111_test','scratch_constants110_test','scratch_wchar108_test']]:
        subprocess.run([sys.executable,'-X','utf8',*cmd],cwd=ROOT,check=True,timeout=210)
    accept()
if __name__=='__main__':main()
