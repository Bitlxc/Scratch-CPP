"""Typed pointers across separate units, template declarations and const paths."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage136"
HEADER = """#pragma once
class Counter;
template<class T> class Transfer {
public:
 int copy(T *dst,const T *src){dst->set(src->get()+1);return dst->value;}
};
typedef Transfer<Counter> Ops;
int peer(Counter *dst,const Counter *src);
class Counter {
public:
 int guard=71;
 int value;
 int get() const {return value;}
 void set(int n){value=n;}
};
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Counter a;Counter b;a.value=5;b.value=41;const Counter &src=b;
 std::cout<<peer(&a,&src)<<std::endl;
 std::cout<<a.value<<std::endl;
 Ops ops;std::cout<<ops.copy(&a,&a)<<std::endl;
 std::cout<<a.value<<std::endl;
 std::cout<<b.value<<std::endl;
 std::cout<<a.guard<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(Counter *dst,const Counter *src){Ops ops;int x=ops.copy(dst,src);dst->value=x+2;return dst->get();}
"""
EXPECTED = "44\n44\n45\n45\n41\n71\n"
BAD = [
    (HEADER + "int f(const Counter *p){p->value=1;return 0;}", "E501"),
    (HEADER + "int f(const Counter *p){p->set(1);return 0;}", "E551"),
    (HEADER + "int f(const Counter *a){return peer(a,a);}", "E1363"),
    (HEADER + "int f(){Counter a;const Counter &r=a;return peer(&r,&a);}", "E1363"),
    (
        HEADER
        + "class Other{public:int value;};int f(){Other x;Counter y;return peer(&x,&y);}",
        "E1362",
    ),
    ("class Pending;int f(Pending *p){return p->x;}", "E1353"),
]
METHODS = {n: {"fn:Transfer#cls#Counter::copy/3"} for n in ("main", "lib")}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 136)
