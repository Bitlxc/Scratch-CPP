"""Stage 106: two native translation units, block VM parity, diagnostics and object-only link."""
from tests.scratch_multi88_test import ROOT,sha
from tests.scratch_charptr106_test import OUT,EXPECTED,BAD
import sys,subprocess,json


def accept():
    h=sha((ROOT/'ScratchVM.sb3').read_bytes())
    r=json.loads((OUT/'report.json').read_bytes())
    u=json.loads((ROOT/'out/bench7zr/objects/report.json').read_bytes())
    assert r['sb3']==u['sb3']==h and r['passed'] and u['complete'] and len(u['units'])==4
    first,*negative,last=r['cases']
    assert first['command']=='coff main lib' and last['command']=='objlink main lib'
    assert first['sha256']==last['sha256']==r['image']==sha((OUT/'Pointers106.exe').read_bytes())
    for row in (first,last):
        assert row['passed'] and row['windows']==0 and row['stdout']==EXPECTED
        assert row['vm']==['exited',0,EXPECTED,'',0,0]
    assert len(negative)==len(BAD)
    for case,(_,error) in zip(negative,BAD):
        assert case['passed'] and error in case['error'] and case['previous_exe_preserved']
    result=dict(passed=True,sb3=h,image=r['image'],native_and_vm=EXPECTED,source_free_relink=True,rejections=len(negative),upstream_count=u['count'],units=u['units'])
    (OUT/'acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',h,first['vm'],len(negative))
    return result


def main():
    for command in [['build_scratch_vm.py'],['-m','tests.scratch_charptr106_test'],['-m','tests.scratch_unsigned105_test'],['-m','tests.objects_7zr']]:
        subprocess.run([sys.executable,'-X','utf8',*command],cwd=ROOT,check=True,timeout=210)
    accept()
if __name__=='__main__':main()
