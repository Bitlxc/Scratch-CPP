"""Test receiver overloads independently from pointee const, including void* slots."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage127"
HEADER = """#pragma once
template<class T> class Range {
public:
 T *items;
 const T* view() const {return items;}
 T* raw() const {return items;}
 T* empty(){return nullptr;}
 T* data(){return items;}
 const T* data() const {return items;}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned int a[3];a[0]=9;a[1]=12;a[2]=33;
 Range<unsigned> r;r.items=a;const Range<unsigned>& c=r;
 unsigned i=1;r.data()[i++]=4294967295u;
 std::cout<<i<<std::endl;
 std::cout<<c.data()[1]<<std::endl;
 c.raw()[0]=47;
 std::cout<<c.view()[0]<<std::endl;
 std::cout<<a[2]<<std::endl;
 unsigned char b[2];b[0]=2;b[1]=17;
 Range<unsigned char> bytes;bytes.items=b;bytes.data()[0]=511;
 std::cout<<(int)bytes.view()[0]<<std::endl;
 std::cout<<(int)b[1]<<std::endl;
 bool flags[2];flags[0]=false;flags[1]=false;
 Range<bool> bits;bits.items=flags;bits.data()[1]=8;
 std::cout<<(int)bits.view()[1]<<std::endl;
 int x=7;void *p[2];p[0]=nullptr;p[1]=nullptr;
 Range<void*> slots;slots.items=p;slots.data()[1]=&x;
 std::cout<<(slots.view()[1]==&x)<<std::endl;
 std::cout<<(p[0]==nullptr)<<std::endl;
 std::cout<<(r.empty()==nullptr)<<std::endl;
 std::cout<<peer(61)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){unsigned a[2];a[0]=x;a[1]=7;Range<unsigned> r;r.items=a;return (int)r.view()[0];}
"""
EXPECTED = "2\n4294967295\n47\n33\n255\n17\n1\n1\n1\n1\n61\n"
BAD = [
    (
        "template<class T> class C{public:T* f(){return;}};int f(){C<unsigned> c;return c.f()[0];}",
        "E1273",
    ),
    (
        "template<class T> class C{public:T* p;T* f(){return p;}};int f(){C<bool> c;const C<bool>& r=c;return r.f()[0];}",
        "E551",
    ),
    (
        "template<class T> class C{public:bool* p;T* f(){return p;}};int f(){C<unsigned> c;return c.f()[0];}",
        "E1273",
    ),
    (HEADER + "int f(){Range<unsigned> r; r.view()[0]=1;return 0;}", "E1268"),
    (
        HEADER
        + "int f(){Range<bool> r; const Range<bool>& c=r;c.data()[1]=true;return 0;}",
        "E1268",
    ),
    (
        HEADER
        + "int f(){Range<unsigned> r;Range<unsigned> q;q.items=r.view();return 0;}",
        "E503",
    ),
    (
        "template<class T> class C{public:T* bad(){return 9;}};int f(){C<unsigned> c;return c.bad()[0];}",
        "E1273",
    ),
    (
        "template<class T> class C{public:T* f(){return nullptr;}T* f(){return nullptr;}};int f(){C<bool> c;return 0;}",
        "E1272",
    ),
]


def method(t, n, cv):
    return f"fn:Range#cls#{t}::{n}#ptr127#{cv}/1"


METHODS = {
    "main": {
        method(t, n, cv)
        for t in ("u32", "u8", "bool", "vptr")
        for n, cv in [("data", "rw"), ("view", "ro")]
    }
    | {
        method("u32", "data", "ro"),
        method("u32", "raw", "ro"),
        method("u32", "empty", "rw"),
    },
    "lib": {method("u32", "view", "ro")},
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 127)
