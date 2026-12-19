"""Check preprocessed spellings as well as executed output."""

from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright
from tests.preprocess_7zr import inspect
from pathlib import Path
import json, tempfile

OUT = ROOT / "out/stage102"
program = r"""#include <iostream>
#define L 999
#define V 201103L
#define CAT(a,b) a ## b
#define TRIPLE(a,b,c) a ## b ## c
#define NAME(x) #x
#define N42 37
#if V >= 201103L && 0x2aUL == 052 && 0b101010 == 42ULL && 0XFFu == 255
int main(){std::cout<<CAT(N,42)<<":"<<TRIPLE(1,2,3)<<":"<<NAME(a+b  *  c)<<std::endl;return 0;}
#else
#error bad condition
#endif
"""
checks = [
    ("#define PATH L'\\\\'\n#if PATH == 92 && L'\\\\' != L'/' && 'a' != 'A' && '\\n' == 10\nCHAR_OK\n#endif", ['CHAR_OK']),

    ('#define A(x) x + 1 '+chr(92)+'\n\n#define B(x) A(x)\nB(9)', ['9','+','1']),
    ('#define C(x) x '+chr(92)+'\r\n\r\n#define D 7\r\nC(D)', ['7']),
    (
        "#if defined(_WIN32) && defined(_WIN64) && _M_X64 == 100 && defined(__cplusplus) && !defined(_MSC_VER)\nOK\n#endif",
        ["OK"],
    ),
    ("#error DiagnosticTest", "E829"),
    ("#define F(a,b) a ## b\nF(,hello) F(world,) F(,)", ["hello", "world"]),
    ("#define F(a,b) a ## b\nF(x + a,b + y)", ["x", "+", "ab", "+", "y"]),
    ("#define STR(x) #x\nSTR() STR(A+B)", ['""', '"A+B"']),
    ("#define ID(x) x\n#if ID(0x2aLL) == 42\nGOOD\n#endif", ["GOOD"]),
    ("#if 0b12\n#endif", "E825"),
    ("#if 1uLl\n#endif", "E825"),
    ("#if 9007199254740992ULL\n#endif", "E826"),
    ("#define F(x) x ##", "E827"),
    ("#define BAD(x) #other", "E828"),
    ("#define F(x) x ## +\nF(name)", "E827"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {"sb3": sha((ROOT / "ScratchVM.sb3").read_bytes()), "tests": [], "run": [], "passed": False}
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "local", report["run"])
        try:
            for src, expected in checks:
                (w.files / "probe.h").write_bytes((src + "\n").encode("utf8"))
                (w.files / "probe.cpp").write_text('#include "probe.h"\n', encoding="utf8")
                row = inspect(w, "probe.cpp")
                tokens = w.ev("lab.vars['lToken'].value")
                actual = [str(x) for x in tokens[:-1]] if row["success"] else row["diagnostic"]
                report["tests"].append(
                    dict(src=src, expected=expected, actual=actual, file=row["diagnostic_file"])
                )
                print(src.splitlines()[0], actual, flush=True)
                if isinstance(expected, list):
                    assert actual == expected and tokens[-1] == "<EOF>"
                else:
                    assert expected in actual and row["diagnostic_file"] == "probe.h"
            (w.files / "probe.h").write_text('#include "probe.h"\n', encoding="utf8")
            cycle = inspect(w, "probe.cpp")
            assert not cycle["success"] and "包含过多" in cycle["diagnostic"]
            report["cycle_depth"] = len(cycle["requested_headers"])
            (w.files / "probe.h").write_text("int value;\n", encoding="utf8")
            (w.files / "probe.cpp").write_text('#include "probe.h"\n' * 20, encoding="utf8")
            shallow = inspect(w, "probe.cpp")
            assert shallow["success"] and len(shallow["requested_headers"]) == 20
            report["shallow"] = 20
            (w.files / "main.cpp").write_text(program, encoding="utf8")
            image = w.build("coff main", "37:123:a+b * c\n")
            (OUT / "Macros102.exe").write_bytes(image)
            report["passed"] = True
        finally:
            (OUT / "tests.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            b.close()


if __name__ == "__main__":
    main()
