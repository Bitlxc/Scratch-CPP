"""Independent byte-level oracles and source-free link with a two-unit PE."""

from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright
from pathlib import Path
import json, tempfile

OUT = ROOT / "out/stage109"
HEADER = """#pragma once
typedef unsigned char Byte;
Byte wrap(int n);
int promoted(Byte b);
Byte *put(Byte *out, Byte value);
"""
LIB = """#include "byte.h"
unsigned char wrap(int n){return n;}
int promoted(unsigned char b){return b+1;}
Byte *put(Byte *out, Byte value){*out=value;return out+1;}
"""
MAIN = """#include <iostream>
#include "byte.h"
int main(){
 unsigned char a=127; Byte b=128; Byte c=255;
 std::cout<<(a+0)<<std::endl;
 std::cout<<promoted(b)<<std::endl;
 std::cout<<promoted(c)<<std::endl;
 std::cout<<(c+1)<<std::endl;
 std::cout<<(a-b)<<std::endl;
 c+=1;std::cout<<(c+0)<<std::endl;
 c--;std::cout<<(c+0)<<std::endl;
 c++;std::cout<<(c+0)<<std::endl;
 c=511;std::cout<<(c+0)<<std::endl;
 int old=c++;std::cout<<old<<std::endl;std::cout<<(c+0)<<std::endl;
 int was=c--;std::cout<<was<<std::endl;std::cout<<(c+0)<<std::endl;
 std::cout<<(wrap(-1)+0)<<std::endl;
 std::cout<<(wrap(256)+0)<<std::endl;
 std::cout<<((Byte)383+0)<<std::endl;
 std::cout<<((unsigned char)384+0)<<std::endl;
 std::cout<<sizeof(Byte)<<std::endl;
 Byte data[3];data[0]=11;data[1]=22;data[2]=33;
 Byte *stop=put(data,c);*stop=258;
 std::cout<<(data[0]+0)<<std::endl;
 std::cout<<(data[1]+0)<<std::endl;
 std::cout<<(data[2]+0)<<std::endl;
 return 0;
}
"""
EXPECTED = "".join(
    str(x) + "\n"
    for x in [127, 129, 256, 256, -1, 0, 255, 0, 255, 255, 0, 0, 255, 255, 0, 127, 128, 1, 255, 2, 33]
)
BAD = [
    ('int main(){unsigned char x="x";return 0;}', "E1091"),
    ("unsigned char *bad(){return 7;}", "E1093"),
    ("int main(){unsigned char *p=4;return 0;}", "E1093"),
]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    r = dict(sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), cases=[], passed=False)
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "build", r["cases"])
        try:
            for n, src in [("byte.h", HEADER), ("main.cpp", MAIN), ("lib.cpp", LIB)]:
                for dest in [OUT, w.files]:
                    (dest / n).write_text(src, encoding="utf8")
            image = w.build("coff main lib", EXPECTED)
            (OUT / "Bytes109.exe").write_bytes(image)
            r["image"] = sha(image)
            for src, code in BAD:
                (w.files / "bad.cpp").write_text(src, encoding="utf8")
                w.build("objcompile bad", error=code)
            linker = Workspace(b, Path(td) / "link", r["cases"])
            try:
                for n in ["main.obj", "lib.obj"]:
                    (linker.files / n).write_bytes((w.files / n).read_bytes())
                assert {p.name for p in linker.files.iterdir()} == {"main.obj", "lib.obj"}
                assert linker.build("objlink main lib", EXPECTED) == image
                r["passed"] = True
            finally:
                linker.close()
        finally:
            (OUT / "report.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8")
            w.close()
            b.close()


if __name__ == "__main__":
    main()
