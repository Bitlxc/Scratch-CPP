"""Stage 105: verify numeric output against an independent oracle on the same image."""
from tests.verify_stage104 import accept as check_layout
from tests.scratch_multi88_test import ROOT,sha
from tests.scratch_unsigned105_test import OUT
import json,sys,subprocess


def accept():
    previous=check_layout()
    r=json.loads((OUT/'unsigned.json').read_bytes())
    run,*bad=r['cases']
    image=OUT/'Unsigned105.exe'
    assert r['passed'] and r['sb3']==previous['sb3']==sha((ROOT/'ScratchVM.sb3').read_bytes())
    assert r['image']==run['sha256']==sha(image.read_bytes())
    expected=''.join(n+'\n' for n in r['expected'])
    assert run['passed'] and run['stdout']==expected and run['windows']==0
    assert run['vm']==['exited',0,expected,'',0,0] and r['count']==len(r['expected'])==56
    assert len(bad)==2 and all(row['passed'] and row['previous_exe_preserved'] and 'E1052' in row['error'] for row in bad)
    report=dict(passed=True,sb3=r['sb3'],image=r['image'],values=r['count'],rejected=len(bad),native_matches_vm=True,layout_regression=previous['passed'],objects=previous['objects'],units=previous['units'])
    (OUT/'acceptance.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',r['sb3'],r['count'],'values',len(bad),'rejections')
    return report


def main():
    for module in ['tests.verify_stage104','tests.scratch_unsigned105_test']:
        subprocess.run([sys.executable,'-X','utf8','-m',module],cwd=ROOT,check=True,timeout=750)
    accept()

if __name__=='__main__':main()
