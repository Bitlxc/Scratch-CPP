"""Compile two same-basename units with aliases; relink without sources."""

import json, tempfile
from pathlib import Path
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright, inspect_obj

OUT = ROOT / "out/stage103"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = dict(sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), passed=False, cases=[])
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(td) / "build", result["cases"])
        try:
            sources = {
                "include/types.h": '#pragma once\ntypedef void (*Callback)(void);\ntypedef void (*Callback)();\nextern "C" { typedef int Count; }\nCount adjust(Count x);\n',
                "app/module.cpp": '#include <iostream>\n#include "../include/types.h"\nint main(){Count x=19;std::cout<<adjust(x)<<std::endl;return 0;}\n',
                "lib/module.cpp": '#include "../include/types.h"\nCount adjust(Count n){return n*2+4;}\n',
            }
            for n, src in sources.items():
                p = w.files / n
                p.parent.mkdir(exist_ok=True, parents=True)
                p.write_text(src, encoding="utf8")
            image = w.build("coff app/module lib/module", "42\n")
            (OUT / "Aliases103.exe").write_bytes(image)
            objects = {p.name: p.read_bytes() for p in w.files.glob("*.obj")}
            assert len(objects) == 2
            result["objects"] = {n: inspect_obj(b) for n, b in objects.items()}
            (w.files/'prototype.cpp').write_text('extern "C" { int f(); int f(void); }', encoding='utf8')
            w.build('objcompile prototype')
            assert w.ev("lab.vars['lC外部签名'].value") == ['int()']
            for code, why in [
                ('extern "C" { typedef int N;', "E1037"),

                ('extern "C" { int f(){return 1;} }', '需要 ;'),
                ("typedef void (*F)(void); typedef int (*F)(void);", "E1032"),
                ("typedef int (*F)(void,int);", "E1034"),
                ("typedef Unknown A;", "E1033"),
                ("typedef float U; U f(){return 2;}", "E1035"),
            ]:
                (w.files / "bad.cpp").write_text(code, encoding="utf8")
                w.build("objcompile bad", error=why)
            link = Workspace(browser, Path(td) / "link", result["cases"])
            try:
                for n, b in objects.items():
                    (link.files / n).write_bytes(b)
                assert {p.name for p in link.files.iterdir()} == set(objects)
                assert link.build("objlink app/module lib/module", "42\n") == image
                result["image"] = sha(image)
                result["passed"] = True
            finally:
                link.close()
        finally:
            (OUT / "aliases.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            browser.close()


if __name__ == "__main__":
    main()
