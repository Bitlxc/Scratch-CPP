"""Static inventory of the original 7zr header graph, including conditional branches.
Does not invoke the compiler.
"""
from pathlib import Path
import json
from tests.scratch_multi88_test import ROOT,sha

SRC = ROOT / 'examples/7zip-24.09'
OUT = ROOT / 'out/bench7zr'
MANIFEST='f9bd66e5e26ec90c8f8dd1f581284e9fe72e506cfd40c9e4546fc3b3b0a02727'


def main():
    meta_raw = (SRC/'sources.json').read_bytes()
    assert sha(meta_raw)==MANIFEST
    meta=json.loads(meta_raw)
    OUT.mkdir(exist_ok=True,parents=True)
    report={'mode':'header dependency inventory','commit':meta['commit'], 'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()), 'units':{},'manifest':MANIFEST}
    for name,h in meta['files'].items():
        assert sha((SRC/name).read_bytes())==h,name
    # Resolve quoted includes in the snapshot. This inventory is lexical, not a successful build.
    import posixpath,re
    for u in meta['units']:
        found={};missing=[];system=set();pending=['CPP/Common/'+u+'.cpp']
        while pending:
            path=pending.pop()
            if path in found:continue
            found[path]=[]
            text=(SRC/path).read_text(encoding='utf-8-sig',errors='replace')
            for line,src in enumerate(text.splitlines(),1):
                match=re.match(r'^\s*#\s*include\s*([<"])([^">]+)[">]',src)
                if not match: continue
                delim,inc=match.groups()
                if delim=='<':system.add(inc);continue
                resolved=posixpath.normpath(posixpath.join(posixpath.dirname(path),inc))
                found[path].append(dict(line=line,name=inc,resolved=resolved))
                if resolved not in meta['files']:missing.append(resolved)
                elif resolved not in found:pending.append(resolved)
        report['units'][u]={'count':len(found),'external':sorted(system),'missing':sorted(set(missing)),'includes':found}
        print(u,len(found),'local files, missing:',sorted(set(missing))[:8])
    (OUT/'dependencies.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

if __name__=='__main__':main()
