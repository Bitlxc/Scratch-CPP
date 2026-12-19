"""Native and block VM differential checks for unsigned DWORDs."""

from tests.scratch_multi88_test import ROOT, Workspace, sha, sync_playwright
from pathlib import Path
import json, tempfile, random

OUT = ROOT / "out/stage105"
MASK = 2**32 - 1
HEADER = (
    "#ifndef U105_H\n#define U105_H\ntypedef unsigned int Word;\nWord step(Word x, Word n);\n#endif\n"
)
LIB = '#include "word.h"\nWord step(Word x,Word n){return (x/n)+(x%n); }\n'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"passed": False, "sb3": sha((ROOT / "ScratchVM.sb3").read_bytes()), "cases": []}
    lines = []
    expected = []

    def emit(expr, value):
        lines.append("std::cout<<(" + expr + ")<<std::endl;")
        expected.append(str(int(value) & MASK))

    lines.append("Word x=0xffffffffU;unsigned y=0x80000000;unsigned int z=4294967295u;")
    for expr, value in [
        ("x", MASK),
        ("y", 1 << 31),
        ("z", MASK),
        ("x+1", 0),
        ("0u-1", MASK),
        ("x/10", MASK // 10),
        ("x%10", 5),
        ("x>>1", MASK >> 1),
        ("x>>31", 1),
        ("1u<<31", 1 << 31),
        ("x*y", 1 << 31),
        ("x*x", 1),
        ("x>1", 1),
        ("x<=1", 0),
        ("x>=y", 1),
        ("1<x", 1),
        ("x==-1", 1),
        ("y!=x", 1),
        ("x&y", 1 << 31),
        ("y|1", 2147483649),
        ("x^y", 2147483647),
        ("step(x,y)", 2147483648),
        ("x/1", MASK),
    ]:
        emit(expr, value)
    lines += ["x/=10;"]
    emit("x", MASK // 10)
    lines += ["z%=10;"]
    emit("z", 5)
    lines += ["if(y>3){std::cout<<1<<std::endl;}else{std::cout<<0<<std::endl;}"]
    expected.append("1")
    rng = random.Random(105)
    for i in range(6):
        a = rng.randrange(1 << 31, 1 << 32)
        b = rng.randrange(1, 1 << 32)
        lines.append(f"x={a}u;z={b}u;")
        for expr, value in [
            ("x*z", a * b),
            ("x/z", a // b),
            ("x%z", a % b),
            ("x>>13", a >> 13),
            ("x<z", a < b),
        ]:
            emit(expr, value)
    src = '#include <iostream>\n#include "word.h"\nint main(){\n' + "\n".join(lines) + "\nreturn 0;}\n"
    text = "".join(x + "\n" for x in expected)
    result.update(expected=expected, count=len(expected))
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        w = Workspace(browser, Path(td) / "build", result["cases"])
        try:
            for n, s in [("main.cpp", src), ("word.h", HEADER), ("lib.cpp", LIB)]:
                for base in (OUT, w.files):
                    (base / n).write_text(s, encoding="utf8")
            image = w.build("coff main lib", text)
            (OUT / "Unsigned105.exe").write_bytes(image)
            result["image"] = sha(image)
            for literal, diag in [("4294967296u", "E1052"), ("0x100000000U", "E1052")]:
                (w.files / "bad.cpp").write_text(
                    "int main(){unsigned x=" + literal + ";return 0;}", encoding="utf8"
                )
                w.build("objcompile bad", error=diag)
            result["passed"] = True
        finally:
            (OUT / "unsigned.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8"
            )
            w.close()
            browser.close()


if __name__ == "__main__":
    main()
