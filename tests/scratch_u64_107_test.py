"""Compare the same PE on both runtimes with Python integer arithmetic as oracle."""

from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright
from pathlib import Path
import tempfile, json, random

OUT = ROOT / "out/stage107"
MASK = (1 << 64) - 1
HEADER = "#pragma once\ntypedef unsigned long long UInt64;\nUInt64 step(UInt64 a,UInt64 b);\n"
LIB = '#include "wide.h"\nUInt64 step(UInt64 a,UInt64 b){return (a/b)+(a%b);}\n'


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    r = dict(sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()), cases=[], passed=False)
    expected = []
    stmts = []

    def emit(expr, val):
        stmts.append("std::cout<<(" + expr + ")<<std::endl;")
        expected.append(str(int(val) & MASK))

    stmts.append("UInt64 x=18446744073709551615ULL;unsigned long long y=0x20000000000001ULL;")
    for expr, val in [
        ("x", MASK),
        ("y", (1 << 53) + 1),
        ("x+1", 0),
        ("0ULL-1", MASK),
        ("x*x", 1),
        ("x/10", MASK // 10),
        ("x%10", 5),
        ("x>>63", 1),
        ("1ULL<<63", 1 << 63),
        ("x>y", 1),
        ("y<x", 1),
        ("x==y", 0),
        ("x>=x", 1),
        ("y<=y", 1),
        ("x!=y", 1),
        ("step(x,y)", MASK // (2**53 + 1) + MASK % (2**53 + 1)),
    ]:
        emit(expr, val)
    rng = random.Random(107)
    for i in range(5):
        a = rng.randrange(1 << 53, 1 << 64)
        b = rng.randrange(1, 1 << (34 + i * 7))
        stmts.append(f"x={a}ULL;y={b}ULL;")
        for expr, val in [
            ("x+y", a + b),
            ("x-y", a - b),
            ("x*y", a * b),
            ("x/y", a // b),
            ("x%y", a % b),
            ("x>>27", a >> 27),
            ("x<<19", a << 19),
            ("x&y", a & b),
            ("x|y", a | b),
            ("x^y", a ^ b),
            ("step(x,y)", a // b + a % b),
        ]:
            emit(expr, val)
    src = '#include <iostream>\n#include "wide.h"\nint main(){\n' + "\n".join(stmts) + "\nreturn 0;}\n"
    text = "".join(s + "\n" for s in expected)
    r.update(expected=expected, count=len(expected))
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(td) / "build", r["cases"])
        try:
            for name, source in [("wide.h", HEADER), ("main.cpp", src), ("lib.cpp", LIB)]:
                for dest in (OUT, w.files):
                    (dest / name).write_text(source, encoding="utf8")
            image = w.build("coff main lib", text)
            (OUT / "Wide107.exe").write_bytes(image)
            r["image"] = sha(image)
            for v in ["18446744073709551616ULL", "0x10000000000000000ULL"]:
                (w.files / "bad.cpp").write_text(
                    "int main(){unsigned long long a=" + v + ";return 0;}", encoding="utf8"
                )
                w.build("objcompile bad", error="E1071")
            r["passed"] = True
        finally:
            (OUT / "wide.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8")
            w.close()
            browser.close()


if __name__ == "__main__":
    main()
