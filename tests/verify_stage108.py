"""Cross-check 16-bit code units, byte layout and same-image execution."""
import json,subprocess,sys
from tests.scratch_multi88_test import ROOT,sha
from tests.scratch_wchar108_test import OUT,EXPECTED,BAD,raw


def accept():
    h=sha((ROOT/'ScratchVM.sb3').read_bytes())
    r=json.loads((OUT/'report.json').read_bytes())
    probe=json.loads((ROOT/'out/bench7zr/objects/report.json').read_bytes())
    assert r['passed'] and r['sb3']==probe['sb3']==h and probe['complete'] and len(probe['units'])==4
    first,*bad,last=r['cases']
    assert first['command']=='coff main lib' and last['command']=='objlink main lib'
    image=(OUT/'Wide108.exe').read_bytes()
    assert raw in image and first['sha256']==last['sha256']==r['image']==sha(image)
    for row in (first,last):
        assert row['passed'] and row['windows']==0 and row['stdout']==EXPECTED
        assert row['vm']==['exited',0,EXPECTED,'',0,0]
    assert len(bad)==len(BAD)
    for case,(_,error) in zip(bad,BAD):
        assert case['passed'] and error in case['error'] and case['previous_exe_preserved']
    result=dict(passed=True,sb3=h,image=r['image'],native_and_vm=EXPECTED,utf16le=raw.hex(),source_free_relink=True,rejections=len(bad),upstream_count=probe['count'],units=probe['units'])
    (OUT/'acceptance.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified',h,first['vm'],len(bad))
    return result


def main():
    for command in [['build_scratch_vm.py']]+[['-m','tests.'+module] for module in ['scratch_wchar108_test','objects_7zr','scratch_charptr106_test','scratch_u64_107_test']]:
        subprocess.run([sys.executable,'-X','utf8',*command],cwd=ROOT,check=True,timeout=200)
    accept()
if __name__=='__main__':main()
