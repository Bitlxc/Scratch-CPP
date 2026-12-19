"""Same-name file-local constants in independent objects; compare PE with an integer oracle."""

import json, tempfile
from pathlib import Path
from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright

OUT = ROOT / "out/stage110"
HEADER = """#pragma once
typedef unsigned int Word;
typedef unsigned long long Wide;
#define AS_WIDE(n) n ## ULL
Wide peer();
Word other();
"""
MAIN = """#include <iostream>
#include "limits110.h"
static const Word limit=0xFFFFFFFF;
static const Wide top=AS_WIDE(0xFFFFFFFFFFFFFFFF);
static const Wide exactValue=9007199254740993;
static const Wide CaseName=0x20000000000001;
static const Word casename=7;
int firstNonDigit(const char *s){for(;;s++){if(*s<'0' || *s>'9') return *s;}}
int shadow(){int limit=31;return limit;}
int main(){
 std::cout<<limit<<std::endl;
 std::cout<<(limit/10)<<std::endl;
 std::cout<<(limit+1)<<std::endl;
 std::cout<<top<<std::endl;
 std::cout<<(top/10)<<std::endl;
 std::cout<<(top%10)<<std::endl;
 std::cout<<(top+1)<<std::endl;
 std::cout<<exactValue<<std::endl;
 std::cout<<(0xFFFFFFFF>0)<<std::endl;
 std::cout<<(0xFFFFFFFFFFFFFFFF/10)<<std::endl;
 std::cout<<(0X8000000000000000>>63)<<std::endl;
 std::cout<<CaseName<<std::endl;
 std::cout<<casename<<std::endl;
 const char *input="384!";
 std::cout<<firstNonDigit(input)<<std::endl;
 std::cout<<shadow()<<std::endl;
 std::cout<<peer()<<std::endl;
 std::cout<<other()<<std::endl;
 return 0;
}
"""
LIB = """#include "limits110.h"
static const unsigned long long top=0x8000000000000001;
static const unsigned int limit=17;
Wide peer(){return top;}
Word other(){return limit;}
"""
M = 2**64 - 1
W = 2**32 - 1
VALUES = [
    W,
    W // 10,
    0,
    M,
    M // 10,
    M % 10,
    0,
    2**53 + 1,
    1,
    M // 10,
    1,
    2**53 + 1,
    7,
    33,
    31,
    2**63 + 1,
    17,
]
EXPECTED = "".join(str(x) + "\n" for x in VALUES)
BAD = [
    ("int bad(const char *s){for(;;s++){*s='a';return 0;}}", "E772"),
    ("static const int n=2;static const int n=4;", "E1106"),
    ("static const unsigned long long v=0x10000000000000000;", "E1071"),
    ("static const unsigned int n=1;int f(){n=5;return n;}", "E1109"),
    ("static const int n=unknown;", "E1107"),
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
            for n, s in [("limits110.h", HEADER), ("main.cpp", MAIN), ("lib.cpp", LIB)]:
                for dest in (OUT, w.files):
                    (dest / n).write_text(s, encoding="utf8")
            image = w.build("coff main lib", EXPECTED)
            (OUT / "Constants110.exe").write_bytes(image)
            r["image"] = sha(image)
            for source, diag in BAD:
                (w.files / "bad.cpp").write_text(source, encoding="utf8")
                w.build("objcompile bad", error=diag)
            link = Workspace(b, Path(td) / "relink", r["cases"])
            try:
                for n in ["main.obj", "lib.obj"]:
                    (link.files / n).write_bytes((w.files / n).read_bytes())
                assert {p.name for p in link.files.iterdir()} == {"main.obj", "lib.obj"}
                assert link.build("objlink main lib", EXPECTED) == image
                r["passed"] = True
            finally:
                link.close()
        finally:
            (OUT / "report.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8")
            w.close()
            b.close()


if __name__ == "__main__":
    main()
