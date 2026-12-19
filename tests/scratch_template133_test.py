"""Preserve object identity through a nested table of erased pointers."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage133"
HEADER = """#pragma once
class Point {
public:
 int guard=77;
 int x;
 int read() const {return x;}
 void set(int n){x=n;}
};
template<class T> class Index {
public:
 T *items;
 T& operator[](unsigned i){return items[i];}
 const T& operator[](unsigned i) const {return items[i];}
};
typedef Index<void*> Slots;
template<class T> class View {
public:
 Slots slots;
 const T& operator[](unsigned i) const {return *((T *)slots[i]);}
 T& operator[](unsigned i){return *((T *)slots[i]);}
 const T& operator[](int i) const {return *((T *)slots[(unsigned)i]);}
 T& operator[](int i){return *((T *)slots[(unsigned)i]);}
};
int peer(int n);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Point a;Point b;a.x=9;b.x=20;
 void *p[2];p[0]=&a;p[1]=&b;
 View<Point> v;v.slots.items=p;const View<Point>& c=v;
 int i=0;v[i++].set(41);
 unsigned j=1;v[j].x=52;
 std::cout<<i<<std::endl;
 std::cout<<c[0].read()<<std::endl;
 std::cout<<c[j].x<<std::endl;
 Point &alias=v[1];alias.set(63);
 const Point &other=c[1];
 std::cout<<other.read()<<std::endl;
 std::cout<<a.x<<std::endl;
 std::cout<<b.x<<std::endl;
 std::cout<<b.guard<<std::endl;
 std::cout<<peer(83)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int n){Point a;a.x=n;void *arr[1];arr[0]=&a;View<Point> v;v.slots.items=arr;v[0].set(n+1);return a.x;}
"""
EXPECTED = "1\n41\n52\n63\n41\n63\n77\n84\n"
BAD = [
    (
        HEADER + "int f(){View<Point> v;const View<Point>& c=v;c[0].x=1;return 0;}",
        "E501",
    ),
    (
        HEADER + "int f(){View<Point> v;const View<Point>& c=v;c[0].set(1);return 0;}",
        "E551",
    ),
    (
        HEADER
        + "int f(){View<Point> v;const View<Point>& c=v;Point &p=c[0];return 0;}",
        "E1337",
    ),
    (HEADER + "int f(){Point a;const Point &b=a;void *p=&b;return 0;}", "E1172"),
    (
        HEADER.replace("T *)slots", "int *)slots")
        + "int f(){View<Point> v;return v[0].x;}",
        "E1332",
    ),
]


def op(cls, typ, cv):
    return f"fn:{cls}::operator[]#{typ}#{cv}/2"


view = "View#cls#Point"
slots = "Index#cls#vptr"
METHODS = {
    "main": {op(view, typ, cv) for typ in ("int", "u32") for cv in ("rw", "ro")}
    | {op(slots, "u32", cv) for cv in ("rw", "ro")},
    "lib": {op(view, "int", "rw"), op(slots, "u32", "rw")},
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 133)
