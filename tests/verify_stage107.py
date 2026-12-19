"""Validate 64-bit results against the integer oracle and repeat related regressions."""
from tests.scratch_multi88_test import ROOT,sha
from tests.scratch_u64_107_test import OUT
import sys,subprocess,json


def accept():
    h=sha((ROOT/'ScratchVM.sb3').read_bytes())
    wide=json.loads((OUT/'wide.json').read_bytes())
    u=json.loads((ROOT/'out/bench7zr/objects/report.json').read_bytes())
    assert wide['sb3']==u['sb3']==h and wide['passed'] and u['complete']
    run,*bad=wide['cases']
    assert wide['image']==run['sha256']==sha((OUT/'Wide107.exe').read_bytes())
    assert wide['count']==len(wide['expected'])==71
    expected=''.join(v+'\n' for v in wide['expected'])
    assert run['passed'] and run['windows']==0 and run['stdout']==expected and run['vm']==['exited',0,expected,'',0,0]
    assert len(bad)==2 and all('E1071' in row['error'] and row['previous_exe_preserved'] for row in bad)
    results={}
    for n,path in [('unsigned105','stage105/unsigned.json'),('charptr106','stage106/report.json'),('aliases103','stage103/aliases.json')]:
        r=json.loads((ROOT/'out'/path).read_bytes());assert r['sb3']==h and r['passed'],n
        results[n]=r.get('count',len(r['cases']))
    final=dict(passed=True,sb3=h,image=wide['image'],values=wide['count'],rejected=len(bad),regressions=results,objects=u['count'],units=u['units'])
    (OUT/'acceptance.json').write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',h,results,flush=True)
    return final


def main():
    for cmd in [['build_scratch_vm.py']]+[['-m','tests.'+s] for s in ['scratch_u64_107_test','objects_7zr','scratch_unsigned105_test','scratch_charptr106_test','scratch_decl103_test']]:
        subprocess.run([sys.executable,'-X','utf8',*cmd],cwd=ROOT,check=True,timeout=210)
    accept()
if __name__=='__main__':main()
