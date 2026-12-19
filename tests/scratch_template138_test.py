"""Compile the original 7-Zip MyCharUpper and exercise both USER32 modes."""

from tests.template_objects import ROOT, run_objects
from tests.bench_7zr import SRC

OUT = ROOT / "out/stage138"
source = (SRC / "CPP/Common/MyString.h").read_text(encoding="utf-8-sig")
start = source.index("inline wchar_t MyCharUpper(wchar_t c) throw()")
original = source[start : source.index("\n}", start) + 2]
HEADER = """#pragma once
#define _UNICODE 1
wchar_t MyCharUpper(wchar_t c) throw();
int roundtrip(wchar_t *p);
"""
LIB = (
    '#include "box.h"\n'
    + original
    + """
int roundtrip(wchar_t *p){
 UINT_PTR addr=(UINT_PTR)p;
 LPWSTR q=(LPWSTR)addr;
 q[1]=937;
 return (UINT_PTR)q==addr;
}
"""
)
MAIN = """#include <iostream>
#include "box.h"
int main(){
 std::cout<<MyCharUpper(L'a')<<std::endl;
 std::cout<<MyCharUpper(L'Z')<<std::endl;
 std::cout<<MyCharUpper(L'é')<<std::endl;
 std::cout<<MyCharUpper(L'ω')<<std::endl;
 std::cout<<MyCharUpper(L'中')<<std::endl;
 wchar_t buf[6];buf[0]=71;buf[1]=97;buf[2]=233;buf[3]=969;buf[4]=0;buf[5]=72;
 UINT_PTR back=(UINT_PTR)CharUpperW(buf+1);
 std::cout<<(back==(UINT_PTR)(buf+1))<<std::endl;
 for(int i=0;i<6;i++){std::cout<<buf[i]<<std::endl;}
 std::cout<<roundtrip(buf)<<std::endl;
 std::cout<<buf[1]<<std::endl;
 UINT_PTR high=(UINT_PTR)4294967303ULL;
 std::cout<<(UINT_PTR)(LPWSTR)high<<std::endl;
 return 0;
}
"""
EXPECTED = "65\n90\n201\n937\n20013\n1\n71\n65\n201\n937\n0\n72\n1\n937\n4294967303\n"
BAD = [
    ("int f(){return (int)(UINT_PTR)1.5;}", "E1381"),
    ("int f(const wchar_t *p){return (int)(UINT_PTR)CharUpperW(p);}", "E1383"),
    ("int f(const wchar_t *p){return (int)(UINT_PTR)(LPWSTR)p;}", "E1382"),
]
METHODS = {"main": set(), "lib": set()}


def verify_binary():
    """Resolve imported thunks and CALL [RIP+disp32] from both linked images."""
    from struct import unpack_from

    details = {}
    for name in ["Template138.exe", "Reverse138.exe"]:
        data = (OUT / name).read_bytes()

        def u32(p):
            return unpack_from("<I", data, p)[0]

        pe = u32(60)

        def idata(rva):
            assert 4096 <= rva < 7168
            return rva - 4096 + 512

        offset = idata(u32(pe + 24 + 120))
        thunks = []
        while u32(offset + 16):
            dll = data[idata(u32(offset + 12)) :].split(b"\0", 1)[0].lower()
            slot = u32(offset + 16)
            while u32(idata(slot)):
                symbol = data[idata(u32(idata(slot))) + 2 :].split(b"\0", 1)[0]
                if symbol == b"CharUpperW":
                    assert dll == b"user32.dll"
                    thunks.append(slot)
                slot += 8
            offset += 20
        assert len(thunks) == 1, thunks
        calls = [
            8192 + i - 3584
            for i in range(3584, len(data) - 5)
            if data[i : i + 2] == b"\xff\x15"
            and 8192 + i - 3584 + 6 + unpack_from("<i", data, i + 2)[0] == thunks[0]
        ]
        assert len(calls) >= 2, calls
        details[name] = dict(thunk=thunks[0], calls=calls)
    return details


if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 138)
