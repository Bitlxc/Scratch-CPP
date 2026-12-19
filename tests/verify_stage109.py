"""Validate stage 109 artifacts with one consistent compiler fingerprint."""
import json
import subprocess
import sys
from tests.scratch_multi88_test import ROOT, sha
from tests.scratch_byte109_test import OUT, EXPECTED, BAD


def accept():
    version = sha((ROOT / 'ScratchVM.sb3').read_bytes())
    def read(name):
        obj = json.loads((ROOT / 'out' / name).read_bytes())
        assert obj['sb3'] == version, name
        return obj
    current = read('stage109/report.json')
    upstream = read('bench7zr/objects/report.json')
    assert current['passed'] and upstream['complete'] and len(upstream['units']) == 4
    first, *reject, last = current['cases']
    assert first['command'] == 'coff main lib' and last['command'] == 'objlink main lib'
    assert sha((OUT / 'Bytes109.exe').read_bytes()) == current['image'] == first['sha256'] == last['sha256']
    for row in (first, last):
        assert row['passed'] and row['windows'] == 0 and row['stdout'] == EXPECTED
        assert row['vm'] == ['exited', 0, EXPECTED, '', 0, 0]
    assert len(reject) == len(BAD)
    for case, (_, code) in zip(reject, BAD):
        assert case['passed'] and code in case['error'] and case['previous_exe_preserved']
    unsigned = read('stage105/unsigned.json')
    wide = read('stage108/report.json')
    assert unsigned['passed'] and unsigned['count'] == 56 and wide['passed']
    summary = dict(passed=True, sb3=version, image=current['image'], output=EXPECTED,
                   values=len(EXPECTED.splitlines()), rejections=len(reject), source_free_relink=True,
                   unsigned105=unsigned['count'], wchar108=wide['passed'], units=upstream['units'],
                   upstream_count=upstream['count'])
    (OUT / 'acceptance.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print('verified', version, summary['values'], summary['upstream_count'])
    return summary


def main():
    for command in [['build_scratch_vm.py']] + [['-m','tests.' + n] for n in (
            'scratch_byte109_test','objects_7zr','scratch_unsigned105_test','scratch_wchar108_test')]:
        subprocess.run([sys.executable,'-X','utf8',*command],cwd=ROOT,check=True,timeout=210)
    accept()

if __name__ == '__main__':
    main()
