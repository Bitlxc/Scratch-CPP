"""Cross-module unsigned comparator with protected subrange boundaries."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage128"
HEADER = """#pragma once
int ascending(const unsigned *a,const unsigned *b,void *ctx);
int descending(const unsigned *a,const unsigned *b,void *ctx);
template<class T> class Order {
public:
 static int sort(T* p,int n,int (*compare)(const T*,const T*,void *),void *ctx){
  for(int i=0;i<n;i++){
   for(int j=1;j<n-i;j++){
    if(compare(p+j-1,p+j,ctx)>0){T tmp=p[j];p[j]=p[j-1];p[j-1]=tmp;}
   }
  }
  return n;
 }
};
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned a[8];a[0]=77;a[1]=4294967295u;a[2]=3;a[3]=0;a[4]=2147483648u;a[5]=3;a[6]=1;a[7]=88;
 int tag=1;void *ctx=&tag;
 int count=Order<unsigned>::sort(a+1,6,ascending,ctx);
 for(int i=0;i<8;i++){std::cout<<a[i]<<std::endl;}
 Order<unsigned>::sort(a+1,count,&descending,ctx);
 for(int j=0;j<8;j++){std::cout<<a[j]<<std::endl;}
 return 0;
}
"""
LIB = """#include "box.h"
int ascending(const unsigned *a,const unsigned *b,void *ctx){if(!ctx)return 0;if(a[0]>b[0])return 1;if(a[0]<b[0])return -1;return 0;}
int descending(const unsigned *a,const unsigned *b,void *ctx){if(!ctx)return 0;if(a[0]<b[0])return 1;if(a[0]>b[0])return -1;return 0;}
"""
VALUES = [4294967295, 3, 0, 2147483648, 3, 1]
EXPECTED = "".join(
    f"{v}\n" for rev in (False, True) for v in [77, *sorted(VALUES, reverse=rev), 88]
)
BAD = [
    ("int f(const unsigned *p){p[0]=1;return 0;}", "E502"),
    (
        "int f(int (*cb)(const unsigned*,const unsigned*,void *),int *a,void *ctx){return cb(a,a,ctx);}",
        "E1213",
    ),
    ("int f(int (*cb)(const unsigned*,const int*,void *)){return 0;}", "E1212"),
]
METHODS = {
    "main": {"fn:Order#cls#u32::sort$_pu125_int_cbu32128_vptr$int/4"},
    "lib": set(),
}


def verify_binary():
    """Confirm the address-taking REL32 entries reference real external definitions."""
    from struct import unpack_from
    from tests.verify_stage103 import symbols

    def text(raw):
        for i in range(unpack_from("<H", raw, 2)[0]):
            section, _, _, length, offset, rel, _, count, _, _ = unpack_from(
                "<8sIIIIIIHHI", raw, 20 + 40 * i
            )
            if section.rstrip(b"\0") == b".text":
                return raw[offset : offset + length], rel, count
        raise AssertionError("no .text")

    obj = (OUT / "main.obj").read_bytes()
    lib = (OUT / "lib.obj").read_bytes()
    syms = symbols(obj)
    defined = {
        s["name"] for s in symbols(lib) if s["section"] == 1 and s["storage"] == 2
    }
    code, rel, count = text(obj)
    targets = {}
    for i in range(count):
        pos, index, kind = unpack_from("<IIH", obj, rel + 10 * i)
        if code[pos - 3 : pos] != bytes.fromhex("488d05"):
            continue
        sym = syms[index]
        if not sym["name"].startswith("fn:"):
            continue
        assert kind == 4 and sym["section"] == 0 and sym["name"] in defined, sym
        targets[sym["name"]] = pos
    assert set(targets) == {
        "fn:ascending$_pu125_pu125_vptr$int/3",
        "fn:descending$_pu125_pu125_vptr$int/3",
    }, targets
    # Look for the register-indirect call followed by the Win64 caller-stack restore.
    pattern = bytes.fromhex("ffd0488b642440")
    assert code.count(pattern) == 1
    for exe in ["Template128.exe", "Reverse128.exe"]:
        assert (OUT / exe).read_bytes().count(pattern) >= 1
    return {"address_rel32": targets, "call_rax_sites": code.count(pattern)}


if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 128)
