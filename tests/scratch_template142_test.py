"""Real 7-Zip accessor bodies plus observably different signed/unsigned overloads."""

from tests.template_objects import ROOT, run_objects
from tests.bench_7zr import SRC

OUT = ROOT / "out/stage142"
ACCESSORS = "\n".join(
    (SRC / "CPP/Common/MyString.h")
    .read_text(encoding="utf-8-sig")
    .splitlines()[333:338]
)
HEADER = (
    """#pragma once
class Window {
public:
 char *_chars;
 unsigned _len;
"""
    + ACCESSORS
    + """
 const char *pick(int n) const {return _chars+n;}
 const char *pick(unsigned n) const {return _chars+n+1;}
 char *base(){return _chars;}
 const char *base() const {return _chars+1;}
};
int readOne(const char *p);
int change(char *p);
int peer(char *p);
"""
)
MAIN = """#include <iostream>
#include "box.h"
int main(){
 char a[6];a[0]=35;a[1]=65;a[2]=66;a[3]=67;a[4]=0;a[5]=90;
 Window w;w._chars=a+1;w._len=3;const Window &r=w;
 int i=1;unsigned u=1;
 std::cout<<readOne(r.Ptr())<<std::endl;
 std::cout<<readOne(r.Ptr(i))<<std::endl;
 std::cout<<readOne(w.Ptr(u))<<std::endl;
 std::cout<<readOne(r.RightPtr(u))<<std::endl;
 std::cout<<(int)r.pick(i)[0]<<std::endl;
 std::cout<<(int)r.pick(u)[0]<<std::endl;
 std::cout<<(int)w.base()[0]<<std::endl;
 std::cout<<(int)r.base()[0]<<std::endl;
 std::cout<<change(r.Ptr_non_const())<<std::endl;
 std::cout<<(int)a[1]<<std::endl;
 std::cout<<peer(a+1)<<std::endl;
 std::cout<<(int)a[0]<<(int)a[4]<<(int)a[5]<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int readOne(const char *p){return (int)p[0];}
int change(char *p){p[0]=88;return (int)p[1];}
int peer(char *p){Window w;w._chars=p;w._len=3;unsigned n=2;return (int)w.Ptr()[0]*100+(int)w.RightPtr(n)[0];}
"""
EXPECTED = "65\n66\n66\n67\n66\n67\n65\n66\n66\n88\n8866\n35090\n"
BAD = [
    ("class X {public:char *f(double n){return 0;}};", "E1421"),
    (
        "class X {public:char *p;char *f(){return p;}const char *f(){return p;}};",
        "E1422",
    ),
    (HEADER + "int f(){Window w;return change(w.Ptr());}", "E801"),
    (HEADER + "int f(){Window w;return readOne(w.pick());}", "E1424"),
    (HEADER + "int f(){Window w;return readOne(w.Ptr(2.5));}", "E1423"),
    (
        "class X {public:char *p;char *g(){return p;}};int f(){X v;const X &r=v;return (int)r.g()[0];}",
        "E551",
    ),
    ("class X {public:char *f(){return;}};", "E1273"),
    (
        "class X {public:char *p;const char *f(){return p;}char *g(){return f();}};",
        "E1061",
    ),
]
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 142)
