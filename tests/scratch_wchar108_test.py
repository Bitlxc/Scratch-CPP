"""Exercise literal encoding, WORD stores, pointer stride, and cross-unit end pointers."""

from pathlib import Path
import json, tempfile
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright

OUT = ROOT / "out/stage108"
HEAD = """#pragma once
wchar_t *put(wchar_t *p) throw();
const wchar_t *next(const wchar_t *p);
int inspect(const wchar_t *p, const wchar_t **stop);
"""
LIB = """#include "wide.h"
wchar_t *put(wchar_t *p) throw(){*p=L'中';p++;return p;}
const wchar_t *next(const wchar_t *p){return p+1;}
int inspect(const wchar_t *p, const wchar_t **stop){*stop=p+3;return p[0];}
"""
MAIN = """#include <iostream>
#include "wide.h"
int main(){
 const wchar_t *p=L"中😀Z";
 const wchar_t *end=L"";
 std::cout<<sizeof(wchar_t)<<std::endl;
 std::cout<<inspect(p,&end)<<std::endl;
 std::cout<<*next(p)<<std::endl;
 std::cout<<p[2]<<std::endl;
 std::cout<<*end<<std::endl;
 std::cout<<end[1]<<std::endl;
 wchar_t buf[4];buf[0]=65;buf[1]=66;buf[2]=65535;buf[3]=0;
 wchar_t *tail=put(buf);*tail=L'文';
 std::cout<<buf[0]<<std::endl;std::cout<<buf[1]<<std::endl;
 std::cout<<buf[2]<<std::endl;std::cout<<buf[3]<<std::endl;
 return 0;}
"""
raw = "中😀Z".encode("utf-16-le") + bytes(2)
EXPECTED = "".join(
    str(v) + "\n"
    for v in [
        2,
        *[int.from_bytes(raw[i : i + 2], "little") for i in range(0, len(raw), 2)],
        ord("中"),
        ord("文"),
        65535,
        0,
    ]
)
BAD = [
    ("int f(const wchar_t *p){*p=0;return 0;}", "E1087"),
    ("wchar_t *f(const wchar_t *p){return p;}", "E1083"),
    ('int f(){wchar_t *p=L"x";return 0;}', "E1083"),
    ("int f(const wchar_t **p){*p=42;return 0;}", "E1082"),
]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    r = dict(sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), cases=[], passed=False)
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(td) / "build", r["cases"])
        try:
            for name, s in [("wide.h", HEAD), ("main.cpp", MAIN), ("lib.cpp", LIB)]:
                for dest in (OUT, w.files):
                    (dest / name).write_text(s, encoding="utf8")
            image = w.build("coff main lib", EXPECTED)
            assert raw in image
            (OUT / "Wide108.exe").write_bytes(image)
            r.update(image=sha(image), utf16le=raw.hex())
            for src, code in BAD:
                (w.files / "bad.cpp").write_text(src, encoding="utf8")
                w.build("objcompile bad", error=code)
            link = Workspace(browser, Path(td) / "link", r["cases"])
            try:
                for n in ["main.obj", "lib.obj"]:
                    (link.files / n).write_bytes((w.files / n).read_bytes())
                assert set(p.suffix for p in link.files.iterdir()) == {".obj"}
                assert link.build("objlink main lib", EXPECTED) == image
                r["passed"] = True
            finally:
                link.close()
        finally:
            (OUT / "report.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8")
            w.close()
            browser.close()


if __name__ == "__main__":
    main()
