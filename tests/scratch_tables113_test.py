"""Check actual COFF bytes, private storage, REL32, native and block VM behavior."""

from pathlib import Path
import json, struct, tempfile
from tests.scratch_multi88_test import (
    ROOT,
    Workspace,
    sha,
    inspect_obj,
    sync_playwright,
)
from tests.verify_stage103 import symbols

OUT = ROOT / "out/stage113"
HEADER = """#pragma once
typedef unsigned char Byte;
extern const char letters[16];
extern const Byte octets[5];
extern int before;
extern int after;
int peer(int i);
int sample(const Byte *src, size_t i);
"""
MAIN = """#include <iostream>
#include "tables.h"
static const Byte local[]={4,5,6};
int main(){
 int k=15;
 size_t cursor=4294967295ULL;
 std::cout<<(++cursor)<<std::endl;
 std::cout<<(--cursor)<<std::endl;
 size_t j=0;
 std::cout<<(octets[++j]+0)<<std::endl;
 std::cout<<(octets[--j]+0)<<std::endl;
 std::cout<<before<<std::endl;
 std::cout<<letters[0]<<letters[9]<<letters[k]<<std::endl;
 std::cout<<(octets[0]+0)<<std::endl;
 std::cout<<(octets[1]+0)<<std::endl;
 std::cout<<(octets[2]+0)<<std::endl;
 std::cout<<(octets[4]+0)<<std::endl;
 std::cout<<after<<std::endl;
 std::cout<<(local[1]+0)<<std::endl;
 std::cout<<peer(1)<<std::endl;
 std::cout<<sample(octets,1ULL)<<std::endl;
 return 0;
}
"""
LIB = """#include "tables.h"
int before=37;
alignas(16) const char letters[16]={'0','1','2','3','4','5','6','7','8','9','A','B','C','D','E','F'};
const Byte octets[5]={0,128,255,};
int after=91;
static const Byte local[]={6,7,8};
int peer(int i){return local[i]+octets[i];}
int sample(const Byte *src, size_t i){int x=src[i];src++;return x+*src;}
"""
EXPECTED = "4294967296\n4294967295\n128\n0\n37\n09F\n0\n128\n255\n0\n91\n5\n135\n256\n"
BAD = [
    ("int f(const unsigned char *p){*p=2;return 1;}", "E1138"),
    ("int f(const unsigned char *p){p[0]=2;return 1;}", "E1138"),
    ("const char a[2]={1,2,3};", "E1135"),
    ("const unsigned char a[]={256};", "E1136"),
    ("extern const char a[2];const char a[3]={1};", "E1132"),
    ("extern const char a[2];int f(){a[0]=1;return 0;}", "E1138"),
    ("static const char a[0]={};", "E1131"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r = dict(
        passed=False,
        sb3=sha((ROOT / "ScratchVM.sb3").read_bytes()),
        runs=[],
        objects={},
    )
    with tempfile.TemporaryDirectory(dir=OUT) as td, sync_playwright() as pw:
        b = pw.chromium.launch(
            executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        )
        try:
            w = Workspace(b, Path(td) / "build", r["runs"])
            try:
                for n, s in [
                    ("tables.h", HEADER),
                    ("main.cpp", MAIN),
                    ("lib.cpp", LIB),
                ]:
                    for dest in (w.files, OUT):
                        (dest / n).write_text(s, encoding="utf8")
                objects = {}
                for n in ("main", "lib"):
                    w.build("objcompile " + n)
                    raw = (w.files / (n + ".obj")).read_bytes()
                    objects[n] = raw
                    (OUT / (n + ".obj")).write_bytes(raw)
                    row = inspect_obj(raw)
                    row["data_symbols"] = [
                        x for x in symbols(raw) if x["name"].startswith("data:")
                    ]
                    r["objects"][n] = row
                    assert 4 in row["relocations"] and any(
                        x["name"] == "data:local" and x["storage"] == 3
                        for x in row["data_symbols"]
                    )
                offsets = {x["name"]: x["offset"] for x in row["data_symbols"]}
                print(offsets, flush=True)
                start = struct.unpack_from("<I", raw, 80)[0]
                data = raw[start : start + row["sections"][".data"]]
                for name, val in [
                    ("letters", b"0123456789ABCDEF"),
                    ("octets", bytes([0, 128, 255, 0, 0])),
                    ("local", bytes([6, 7, 8])),
                ]:
                    i = offsets["data:" + name]
                    assert i % 16 == 0 and data[i : i + len(val)] == val, (
                        i,
                        data.hex(),
                    )
                assert offsets["data:after"] % 8 == 0
                assert int.from_bytes(data[offsets["data:after"] :][:4], "little") == 91
            finally:
                w.close()
            w = Workspace(b, Path(td) / "link", r["runs"])
            try:
                for n, data in objects.items():
                    (w.files / (n + ".obj")).write_bytes(data)
                assert {p.name for p in w.files.iterdir()} == {"main.obj", "lib.obj"}
                image = w.build("objlink main lib", EXPECTED)
                (OUT / "Tables113.exe").write_bytes(image)
                assert w.build("objlink lib main", EXPECTED) != image
                w.build("objlink main", error="未定义符号")
                for src, why in BAD:
                    (w.files / "bad.cpp").write_text(src, encoding="utf8")
                    w.build("objcompile bad", error=why)
                r.update(
                    passed=True,
                    source_free_link=True,
                    image=sha(image),
                    expected=EXPECTED,
                    rejected=len(BAD) + 1,
                )
            finally:
                w.close()
        finally:
            (OUT / "report.json").write_text(
                json.dumps(r, ensure_ascii=False, indent=2), encoding="utf8"
            )
            b.close()


if __name__ == "__main__":
    main()
