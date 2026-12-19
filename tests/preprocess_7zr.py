"""Run the block preprocessor only, with original nested source paths."""
import json
import tempfile
from pathlib import Path
from tests.bench_7zr import OUT, SRC, MANIFEST
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright


def inspect(w, source):
    (w.files / 'project.txt').write_text('preprocess '+source+'\n',encoding='utf8')
    w.ev("()=>{vm.stopAll();lab.vars['v状态'].value='pending';vm.greenFlag()}")
    w.page.wait_for_function("/^(成功|失败)/.test(lab.vars['v状态'].value)",timeout=60000)
    state = w.ev("[lab.vars['v状态'].value,lab.vars['v错误'].value,lab.vars['l已读文件'].value,lab.vars['lToken'].value.length,lab.vars['v模式'].value]")
    status,error,headers,count,mode=state
    assert mode=='preprocess' and not w.exe.exists() and not list(w.files.rglob('*.obj')),state
    assert (status=='成功 · 预处理' and not error) or (status.startswith('失败') and error),state
    tokens=w.ev("lab.vars['lToken'].value")
    if not error:
        assert tokens[-1]=='<EOF>' and all(x!='##' for x in tokens)
    if not error and source.startswith('CPP/Common/'):
        (OUT/(Path(source).stem+'.tokens.json')).write_text(json.dumps(tokens,ensure_ascii=False),encoding='utf8')
    return dict(token_sha256=sha(json.dumps(tokens,ensure_ascii=False).encode()),sample=[str(t) for t in tokens if str(t).startswith(('Convert','IByteIn','CParser','CRecordVector'))][:15],success=not error,diagnostic=error,diagnostic_file=w.ev("lab.vars['v预诊断文件'].value"),requested_headers=headers,token_count=count)


def main():
    manifest=(SRC/'sources.json').read_bytes()
    if sha(manifest)!=MANIFEST: raise ValueError('Manifest mismatch')
    meta=json.loads(manifest)
    OUT.mkdir(exist_ok=True,parents=True)
    report=dict(commit=meta['commit'],sb3=sha((ROOT/'ScratchVM.sb3').read_bytes()),mode='preprocess',units={},completed=False)
    def save():
        (OUT/'preprocess.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    save()
    with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
        w=Workspace(b,Path(td)/'probe',[])
        try:
            for name,digest in meta['files'].items():
                raw=(SRC/name).read_bytes()
                if sha(raw)!=digest:raise ValueError(name)
                if name.endswith(('.h','.cpp')):
                    dest=w.files/name
                    dest.parent.mkdir(exist_ok=True,parents=True)
                    dest.write_bytes(raw)
            check=w.files/'check';check.mkdir()
            (check/'entry.cpp').write_text('#include "sibling.h"\n#if VALUE != 42\n#error bad result\n#endif\n',encoding='utf8')
            (check/'sibling.h').write_text('#define VALUE 42\n',encoding='utf8')
            sanity=inspect(w,'check/entry.cpp')
            print('control:',sanity,flush=True)
            assert sanity['success'] and sanity['requested_headers']==['check/sibling.h']
            for unit in meta['units']:
                row=inspect(w,'CPP/Common/'+unit+'.cpp')
                report['units'][unit]=row
                save()
                print(unit,row['diagnostic_file'],row['diagnostic'],len(row['requested_headers']),flush=True)
            assert report['sb3']==sha((ROOT/'ScratchVM.sb3').read_bytes())
            report['completed']=True
            report['preprocessed']=sum(int(v['success']) for v in report['units'].values())
            save()
        finally:
            w.close();b.close()

if __name__=='__main__':
    import sys
    main()
    if '--require-all' in sys.argv:
        final=json.loads((OUT/'preprocess.json').read_bytes())
        if not final['completed'] or final['preprocessed']!=4:
            raise SystemExit('Not all four original units reached EOF')
        for unit,marker in [('IntToString','ConvertInt64ToString'),('StringToInt','ConvertStringToUInt32'),('CommandLineParser','SplitCommandLine'),('MyVector','<EOF>')]:
            raw=(OUT/(unit+'.tokens.json')).read_bytes()
            row=final['units'][unit]
            if not row['success'] or sha(raw)!=row['token_sha256'] or marker not in json.loads(raw):
                raise SystemExit('Unexpected token stream: '+unit)

