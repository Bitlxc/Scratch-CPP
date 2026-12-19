"""COFF address fixups and register-indirect calls with two comparator signatures."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage121"
HEADER = """#pragma once
int ascending(const int *a,const int *b,void *context);
int descending(const int *a,const int *b,void *context);
int difference(int a,int b);
template<class T> class Order {
public:
 static int sort(int (*compare)(const T*,const T*,void *),void *ctx){
  int a[5]; a[0]=4; a[1]=-3; a[2]=9; a[3]=4; a[4]=0;
  for(int i=0;i<5;i++){
   for(int j=1;j<5-i;j++){
    if(compare(&a[j-1],&a[j],ctx)>0){int temp=a[j];a[j]=a[j-1];a[j-1]=temp;}
   }
  }
  for(int k=0;k<5;k++){std::cout<<a[k]<<std::endl;}
  return a[0];
 }
 static int apply(int (*fn)(int,int),int x,int y){return fn(x,y);}
};
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 int tag=1; void *context=&tag;
 int lo=Order<int>::sort(ascending,context);
 int hi=Order<int>::sort(&descending,context);
 std::cout<<Order<int>::apply(difference,hi,lo)<<std::endl;
 return 0;
}
"""
LIB = """#include <iostream>
#include "box.h"
int ascending(const int *a,const int *b,void *context){if(!context)return 0;return difference(*a,*b);}
int descending(const int *a,const int *b,void *context){if(!context)return 0;return *b-*a;}
int difference(int a,int b){return a-b;}
"""
EXPECTED = "-3\n0\n4\n4\n9\n9\n4\n4\n0\n-3\n12\n"
BAD = [
    ("int f(int (*cb)(int,double)){return 0;}", "E1212"),
    ("int f(int (*cb)(int,int)){return cb(1,2,3);}", "E1214"),
    ("int f(int (*cb)(int,int)){return cb(nullptr,2);}", "E1213"),
]
METHODS = {
    "main": {
        "fn:Order#cls#int::sort$_cbppv121_vptr$int/2",
        "fn:Order#cls#int::apply$_cbii121_int_int$int/3",
    },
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
        "fn:ascending$_int_int_vptr$int/3",
        "fn:descending$_int_int_vptr$int/3",
        "fn:difference$_int_int$int/2",
    }, targets
    # Look for the register-indirect call followed by the Win64 caller-stack restore.
    pattern = bytes.fromhex("ffd0488b642440")
    assert code.count(pattern) == 2
    for exe in ["Template121.exe", "Reverse121.exe"]:
        assert (OUT / exe).read_bytes().count(pattern) >= 2
    return {"address_rel32": targets, "call_rax_sites": code.count(pattern)}


if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 121)
