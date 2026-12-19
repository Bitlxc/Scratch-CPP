"""Exact signed 64-bit native/VM differential acceptance."""

from tests.scratch_multi88_test import ROOT, Workspace, sync_playwright, sha
from pathlib import Path
import tempfile, json

OUT = ROOT / "out/stage112"
HEADER = "#pragma once\ntypedef long long Int64;\nInt64 cross(Int64 a, Int64 b);\n"
LIB = '#include "wide.h"\nInt64 cross(Int64 a,Int64 b){return a/b+a%b;}\n'


def truncdiv(a, b):
    return (abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = []
    expected = []

    def add(expr, val):
        cases.append(expr)
        expected.append(str(val))

    src = [
        "#include <iostream>",
        '#include "wide.h"',
        "int main(){",
        "Int64 x=-9223372036854775807LL-1;",
        "Int64 y=9223372036854775807LL;",
    ]
    exprs = [
        ("x", -(1 << 63)),
        ("y", (1 << 63) - 1),
        ("-7LL", -7),
        ("7LL-10LL", -3),
        ("x<0LL", 1),
        ("y>x", 1),
        ("x+1LL", -(1 << 63) + 1),
        ("y-1LL", (1 << 63) - 2),
        ("3037000499LL*3037000499LL", 3037000499**2),
        ("0x20000000000001LL", (1 << 53) + 1),
        ("x/3LL", truncdiv(-(1 << 63), 3)),
        ("x%3LL", -(1 << 63) - truncdiv(-(1 << 63), 3) * 3),
        ("-7LL/3LL", -2),
        ("-7LL%3LL", -1),
        ("7LL/-3LL", -2),
        ("7LL%-3LL", 1),
        ("(-8LL)>>2", -2),
        ("(-9223372036854775807LL)>>4", -576460752303423488),
        ("(-1LL)&255LL", 255),
        ("5LL|2LL", 7),
        ("13LL^7LL", 10),
        ("cross(-100LL,9LL)", truncdiv(-100, 9) + (-100 - truncdiv(-100, 9) * 9)),
        ("cross(100LL,-9LL)", truncdiv(100, -9) + (100 - truncdiv(100, -9) * -9)),
    ]
    for e, v in exprs:
        add(e, v)
    src.extend("std::cout<<(" + e + ")<<std::endl;" for e, v in exprs)
    src.append("return 0;}")
    report = {"passed": False, "cases": cases, "expected": expected, "runs": []}
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(b, Path(td) / "build", report["runs"])
        try:
            for name, text in [
                ("wide.h", HEADER),
                ("main.cpp", "\n".join(src) + "\n"),
                ("lib.cpp", LIB),
            ]:
                (w.files / name).write_text(text, encoding="utf8")
            w.build("objcompile main")
            w.build("objcompile lib")
            main_obj = (w.files / "main.obj").read_bytes()
            lib_obj = (w.files / "lib.obj").read_bytes()
            w.close()
            link = Workspace(b, Path(td) / "source-free", report["runs"])
            try:
                (link.files / "main.obj").write_bytes(main_obj)
                (link.files / "lib.obj").write_bytes(lib_obj)
                assert {p.name for p in link.files.iterdir()} == {"main.obj", "lib.obj"}
                image = link.build("objlink main lib", "\n".join(expected) + "\n")
            finally:
                link.close()
            (OUT / "Signed112.exe").write_bytes(image)
            report.update(
                passed=True,
                source_free_link=True,
                cases_checked=len(cases),
                sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()),
                image=sha(image),
            )
            (OUT / "acceptance.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
            )
        finally:
            try:
                w.close()
            except Exception:
                pass
            b.close()


if __name__ == "__main__":
    main()
