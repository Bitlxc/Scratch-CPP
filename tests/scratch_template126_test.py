"""Check COFF template subscript overloads with real backing arrays."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage126"
HEADER = """#pragma once
template<class T> class Slice {
public:
 T *data;
 const T& operator[](unsigned i) const {return data[i];}
 T& operator[](unsigned i) {return data[i];}
 const T& operator[](int i) const {return data[(unsigned)i];}
 T& operator[](int i) {return data[(unsigned)i];}
 T& first(){return data[0];}
};
int peer(int n);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned int a[3]; a[0]=7;a[1]=8;a[2]=9;
 Slice<unsigned> s; s.data=a; const Slice<unsigned>& c=s;
 unsigned u=1; int i=0;
 s[u]=4294967295u; s[i++]=30;
 std::cout<<i<<std::endl;
 std::cout<<c[u]<<std::endl;
 std::cout<<c[0]<<std::endl;
 s.first()=21;
 std::cout<<a[0]<<std::endl;
 std::cout<<a[2]<<std::endl;
 unsigned char b[2];b[0]=7;b[1]=8;Slice<unsigned char> bytes;bytes.data=b;bytes[0]=511;
 std::cout<<(int)bytes[0]<<std::endl;std::cout<<(int)b[1]<<std::endl;
 bool flags[2];flags[0]=false;flags[1]=false;Slice<bool> bits;bits.data=flags;bits[u]=3;
 std::cout<<(int)flags[1]<<std::endl;
 int x=12; void *arr[2];arr[0]=nullptr;arr[1]=nullptr;Slice<void*> slots;slots.data=arr;slots[1]=&x;
 std::cout<<(slots[1]==&x)<<std::endl;
 std::cout<<(arr[0]==nullptr)<<std::endl;
 std::cout<<peer(38)<<std::endl;return 0;
}
"""
LIB = """#include "box.h"
int peer(int n){int a[2];a[0]=n;a[1]=2;Slice<int> s;s.data=&a[0];s[0]=s[0]+4;return a[0];}
"""
EXPECTED = "1\n4294967295\n30\n21\n9\n255\n8\n1\n1\n1\n42\n"
BAD = [
    (
        HEADER
        + "int f(){Slice<unsigned> s;const Slice<unsigned>& c=s;c[1]=9;return 0;}",
        "E1268",
    ),
    (HEADER + "int f(){Slice<int> s;return s[1.2];}", "E1263"),
    (
        "template<class T> class R{public:T *p; T& operator[](int i){return p[i];} T& operator[](int j){return p[j];}};int f(){R<int> s;return 0;}",
        "E1262",
    ),
    (
        "template<class T> class R{public:T *p; T& operator[](int i){T x;return x;}};int f(){R<int> s;return s[0];}",
        "E1265",
    ),
]


def sym(t, i, cv):
    return f"fn:Slice#cls#{t}::operator[]#{i}#{cv}/2"


METHODS = {
    "main": {sym("u32", i, cv) for i in ("int", "u32") for cv in ("ro", "rw")}
    | {
        "fn:Slice#cls#u32::first/1",
        sym("u8", "int", "rw"),
        sym("bool", "u32", "rw"),
        sym("vptr", "int", "rw"),
    },
    "lib": {sym("int", "int", "rw")},
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 126)
