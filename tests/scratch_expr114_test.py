"""Check compile-time DWORD arithmetic in two independent objects and a clean link."""

from pathlib import Path
import json, tempfile
from tests.scratch_multi88_test import (
    ROOT,
    Workspace,
    sha,
    sync_playwright,
    inspect_obj,
)

OUT = ROOT / "out/stage114"
HEADER = """#pragma once
typedef unsigned int Word;
const unsigned limit = ((unsigned)1 << 31) - 1;
const unsigned int high = limit + 1u;
constexpr unsigned mask = ~0u;
const Word folded = (high >> 29) + 2 * 3;
Word peer();
"""
LIB = """#include "limits.h"
static const Word local = (mask / 10u) + (mask % 10u);
Word peer(){return local;}
"""
CASES = [
    ("limit", 2147483647),
    ("high", 2147483648),
    ("mask", 4294967295),
    ("folded", 10),
    ("local", 1),
    ("peer()", 429496734),
    ("wrapped", 0),
    ("mixed", 0x92),
    ("negative", 4294967294),
    ("rem", 4294967295),
    ("chain", 14),
    ("precedence", 16),
    ("casted", 2147483647),
    ("octal", 67),
    ("nested", 27),
    ("mask/10", 429496729),
    ("high>>31", 1),
]
MAIN = (
    """#include <iostream>
#include "limits.h"
static const Word local=0xffffffffu*0xffffffffu;
const unsigned wrapped = mask+1;
const unsigned mixed = (0xFF & 0xF0) ^ 0x62 | 2;
const unsigned negative = -7 / 3;
const unsigned rem = -7 % 3;
const unsigned chain = 20 - 4 - 2;
const unsigned precedence = 1u << 2 + 2;
const unsigned casted = (unsigned int)-1 >> 1;
const unsigned octal = 0100 | 0b11;
const unsigned nested = (2 + 1) * (4 + 5);
int main(){
"""
    + "".join("std::cout<<(" + e + ")<<std::endl;\n" for e, v in CASES)
    + "return 0;}\n"
)
EXPECTED = "".join(str(v) + "\n" for e, v in CASES)
BAD = [
    ("1u<<32", "E1145"),
    ("1u>>-1", "E1145"),
    ("2/(1-1)", "E1146"),
    ("5%0", "E1146"),
    ("2147483647+1", "E1144"),
    ("missing+1", "E1107"),
    ("1u + (2 * )", "E1143"),
    ("1u<<2; const unsigned x=3", "E1106"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    h = sha((ROOT / "ScratchVM.sb3").read_bytes())
    runs = []
    report = dict(sb3=h, runs=runs, passed=False)
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        try:
            w = Workspace(b, Path(td) / "build", runs)
            try:
                for name, src in [
                    ("limits.h", HEADER),
                    ("main.cpp", MAIN),
                    ("lib.cpp", LIB),
                ]:
                    for folder in [w.files, OUT]:
                        (folder / name).write_text(src, encoding="utf8")
                objs = {}
                for name in ["main", "lib"]:
                    w.build("objcompile " + name)
                    raw = (w.files / (name + ".obj")).read_bytes()
                    objs[name] = raw
                    assert inspect_obj(raw)["sections"][".data"] == 0
                    (OUT / (name + ".obj")).write_bytes(raw)
            finally:
                w.close()
            w = Workspace(b, Path(td) / "link", runs)
            try:
                for name, raw in objs.items():
                    (w.files / (name + ".obj")).write_bytes(raw)
                assert {p.name for p in w.files.iterdir()} == {"main.obj", "lib.obj"}
                image = w.build("objlink main lib", EXPECTED)
                (OUT / "Constants114.exe").write_bytes(image)
                for expr, diag in BAD:
                    (w.files / "bad.cpp").write_text(
                        "const unsigned x=" + expr + ";", encoding="utf8"
                    )
                    w.build("objcompile bad", error=diag)
                assert sha((ROOT / "ScratchVM.sb3").read_bytes()) == h
                report.update(
                    passed=True,
                    image=sha(image),
                    cases=CASES,
                    rejected=len(BAD),
                    source_free_link=True,
                )
            finally:
                w.close()
        finally:
            (OUT / "report.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
            b.close()


if __name__ == "__main__":
    main()
