"""Win64 size_t conversion, high halves, and indexed member access."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage123"
HEADER = """#pragma once
template<class T> class Window {
public:
 T *p;
 T saved[4];
 int get(size_t i){return p[i];}
};
int peer(int n);
"""
MAIN = """#include <iostream>
#include <cstddef>
#include "box.h"
int main(){
 unsigned s=1;
 unsigned high=4294967295u;
 int neg=-1;
 std::cout<<(size_t)neg<<std::endl;
 std::cout<<(size_t)high<<std::endl;
 std::cout<<((size_t)high+1)<<std::endl;
 std::cout<<static_cast<size_t>(4294967297ULL)<<std::endl;
 std::cout<<std::size_t(s+2)<<std::endl;
 int a[4];a[0]=11;a[1]=21;a[2]=37;a[3]=53;
 int *p=&a[0]; size_t i=(size_t)s+1;
 std::cout<<p[(size_t)s+1]<<std::endl;
 std::cout<<*(i+p)<<std::endl;
 std::cout<<*(p+i+1)<<std::endl;
 Window<int> w;w.p=p;w.saved[i]=65;
 std::cout<<w.saved[i]<<std::endl;
 std::cout<<w.get(i)<<std::endl;
 std::cout<<w.p[i]<<std::endl;
 std::cout<<peer(75)<<std::endl;
 return 0;
}
"""
LIB = """#include <cstddef>
#include "box.h"
int peer(int n){int a[2];a[0]=7;a[1]=n;Window<int> w;w.p=&a[0];return w.get((size_t)1);}
"""
EXPECTED = "18446744073709551615\n4294967295\n4294967296\n4294967297\n3\n37\n37\n53\n65\n37\n37\n75\n"
BAD = [
    ("int f(){return (size_t)1.25;}", "E1231"),
    ("int f(){int x=0;const int *p=&x;*(p+(size_t)0)=1;return 0;}", "E502"),
    ("int f(){int x=0;int *p=&x;return *((size_t)1-p);}", "指针仅支持整数加法"),
]
METHODS = {n: {"fn:Window#cls#int::get/2"} for n in ("main", "lib")}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 123)
