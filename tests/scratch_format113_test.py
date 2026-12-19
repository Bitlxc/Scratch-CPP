"""Call the fixed 7-Zip IntToString object without its source in the link root."""

from pathlib import Path
import json, tempfile, ctypes, uuid
from tests.scratch_multi88_test import (
    ROOT,
    Workspace,
    sha,
    inspect_obj,
    sync_playwright,
)
from tests.verify_stage103 import symbols
from tests.bench_7zr import SRC, MANIFEST

OUT = ROOT / "out/stage113"
OBJ = ROOT / "out/bench7zr/objects"


def driver():
    data = bytes(range(16))
    guid = str(uuid.UUID(bytes_le=data)).upper()
    lines = [
        "#include <iostream>",
        "typedef unsigned int UInt32;",
        "typedef unsigned long long UInt64;",
        "typedef long long Int64;",
        "typedef unsigned char Byte;",
        "static const Byte input[]={" + ",".join(map(str, data)) + "};",
    ]
    header = (SRC / "CPP/Common/IntToString.h").read_text(encoding="utf8")
    lines.extend(
        l
        for l in header.splitlines()
        if l.endswith("throw();") and not l.startswith("//")
    )
    lines.extend(["int main(){", "char buf[96];", "wchar_t wide[32];"])
    tests = []

    def case(call, text, wide=False):
        lines.append(call + ";")
        if wide:
            lines.append(
                "for(int i=0;i<" + str(len(text)) + ";i++){std::cout<<(char)wide[i];}"
            )
            lines.append('std::cout<<"/"<<(wide[' + str(len(text)) + "]+0)<<std::endl;")
            text += "/0"
        else:
            lines.append("std::cout<<buf<<std::endl;")
        tests.append(dict(call=call, expected=text))

    for wide in [False, True]:
        arg = "wide" if wide else "buf"
        for bits, values in [
            (32, [0, 9, 10, 2**32 - 1]),
            (64, [17, 2**32, 2**53 + 1, 2**64 - 1]),
        ]:
            for n in values:
                suffix = "u" if bits == 32 else "ULL"
                case(f"ConvertUInt{bits}ToString({n}{suffix},{arg})", str(n), wide)
        for n in [0, -42, -(2**63 - 1), 2**63 - 1]:
            case(f"ConvertInt64ToString({n}LL,{arg})", str(n), wide)
    for n in [0, 8, 0x123456789ABCDEF0, 2**64 - 1]:
        case(f"ConvertUInt64ToOct({n}ULL,buf)", format(n, "o"))
    for n in [0, 255, 2**32 - 1]:
        case(f"ConvertUInt32ToHex({n}u,buf)", format(n, "X"))
        case(f"ConvertUInt32ToHex8Digits({n}u,buf)", format(n, "08X"))
    for n in [0, 2**32, 0x123456789ABCDEF0, 2**64 - 1]:
        case(f"ConvertUInt64ToHex({n}ULL,buf)", format(n, "X"))
    case("RawLeGuidToString(input,buf)", guid)
    case("RawLeGuidToString_Braced(input,buf)", "{" + guid + "}")
    for mode in ["Lower", "Upper"]:
        for n in [0, 16]:
            case(
                f"ConvertDataToHex_{mode}(buf,input,{n}ULL)",
                getattr(data[:n].hex(), mode.lower())(),
            )
    lines.append("return 0;}")
    return "\n".join(lines) + "\n", tests, "".join(t["expected"] + "\n" for t in tests)


def main():
    ctypes.windll.kernel32.SetErrorMode(3)
    OUT.mkdir(parents=True, exist_ok=True)
    meta = (SRC / "sources.json").read_bytes()
    assert sha(meta) == MANIFEST
    for name, digest in json.loads(meta)["files"].items():
        assert sha((SRC / name).read_bytes()) == digest
    up = json.loads((OBJ / "report.json").read_bytes())
    h = sha((ROOT / "ScratchVM.sb3").read_bytes())
    assert up["complete"] and up["sb3"] == h
    unit = up["units"]["IntToString"]
    obj = (OBJ / unit["object"]).read_bytes()
    assert inspect_obj(obj) == unit["details"]
    exports = [
        s["name"] for s in symbols(obj) if s["section"] == 1 and s["storage"] == 2
    ]
    print(exports, flush=True)
    src, tests, expected = driver()
    (OUT / "driver.cpp").write_text(src, encoding="utf8")
    report = dict(
        sb3=h,
        commit=up["commit"],
        object=sha(obj),
        exports=exports,
        tests=tests,
        passed=False,
        runs=[],
    )

    def save():
        (OUT / "format.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
        )

    save()
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        try:
            w = Workspace(b, Path(td) / "build", report["runs"])
            try:
                (w.files / "driver.cpp").write_text(src, encoding="utf8")
                w.build("objcompile driver")
                raw = (w.files / "driver.obj").read_bytes()
                (OUT / "driver.obj").write_bytes(raw)
                assert all(
                    e in [s["name"] for s in symbols(raw) if s["section"] == 0]
                    for e in exports
                )
            finally:
                w.close()
                save()
            w = Workspace(b, Path(td) / "link", report["runs"])
            try:
                (w.files / "driver.obj").write_bytes(raw)
                (w.files / unit["object"]).write_bytes(obj)
                assert {p.name for p in w.files.iterdir()} == {
                    "driver.obj",
                    unit["object"],
                }
                image = w.build("objlink driver CPP/Common/IntToString", expected)
                (OUT / "IntToString113.exe").write_bytes(image)
                report.update(
                    passed=True,
                    image=sha(image),
                    source_free_link=True,
                    count=len(tests),
                )
            finally:
                if w.exe.exists() and not report["passed"]:
                    (OUT / "candidate.exe").write_bytes(w.exe.read_bytes())
                w.close()
                save()
        finally:
            b.close()
    print("verified", len(tests), h, flush=True)


if __name__ == "__main__":
    main()
