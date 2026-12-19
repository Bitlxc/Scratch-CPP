"""Stage 110: exact file constants, isolation, coexisting locals and object-only link."""
import json,subprocess,sys
from tests.scratch_multi88_test import ROOT,sha
from tests.scratch_constants110_test import OUT,EXPECTED,BAD,VALUES

def accept():
    version=sha((ROOT/'ScratchVM.sb3').read_bytes())
    def read(path):
        obj=json.loads((ROOT/'out'/path).read_bytes())
        assert obj['sb3']==version,path
        return obj
    current=read('stage110/report.json')
    upstream=read('bench7zr/objects/report.json')
    assert current['passed'] and upstream['complete'] and len(upstream['units'])==4
    first,*negative,last=current['cases']
    assert first['command']=='coff main lib' and last['command']=='objlink main lib'
    assert sha((OUT/'Constants110.exe').read_bytes())==current['image']==first['sha256']==last['sha256']
    for row in (first,last):
        assert row['passed'] and row['windows']==0 and row['stdout']==EXPECTED
        assert row['vm']==['exited',0,EXPECTED,'',0,0]
    assert len(negative)==len(BAD)
    for row,(_,diag) in zip(negative,BAD):
        assert row['passed'] and diag in row['error'] and row['previous_exe_preserved']
    previous={}
    for path,count in [('stage105/unsigned.json',56),('stage107/wide.json',71)]:
        suite=read(path);assert suite['passed'] and suite['count']==count
        previous[path]=count
    result=dict(sb3=version,passed=True,image=current['image'],values=len(VALUES),rejected=len(negative),native_and_vm=EXPECTED,source_free_relink=True,regressions=previous,units=upstream['units'],objects=upstream['count'])
    (OUT/'acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',version,len(VALUES),len(negative),previous,flush=True)
    return result


def main():
    for cmd in [['build_scratch_vm.py']]+[['-m','tests.'+module] for module in ('scratch_constants110_test','objects_7zr','scratch_unsigned105_test','scratch_u64_107_test')]:
        subprocess.run([sys.executable,'-X','utf8',*cmd],cwd=ROOT,check=True,timeout=220)
    accept()
if __name__=='__main__':main()
