"""Signed and unsigned element offsets, incl. comparator arguments and member arrays."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage122"
HEADER = """#pragma once
int cmp(const int *a,const int *b,void *ctx);
int peer(int n);
template<class T> class Buffer {
public:
 T *data;
 T scratch[4];
 int read(unsigned s){return data[s];}
};
"""
MAIN = """#include <iostream>
#include "box.h"
int probe(int (*compare)(const int*,const int*,void *),void *ctx){
 int a[5]; a[0]=8; a[1]=-3; a[2]=27; a[3]=42; a[4]=91;
 int *p=&a[0]; unsigned s=2; unsigned char u=1;
 std::cout<<*(p+s+1)<<std::endl;
 std::cout<<*(s+p)<<std::endl;
 std::cout<<*(p+u)<<std::endl;
 int *q=p+4; std::cout<<*(q-s)<<std::endl;
 std::cout<<*(q+(-1))<<std::endl;
 std::cout<<*(p-(-2))<<std::endl;
 q-=s; std::cout<<*q<<std::endl;
 q+=u; std::cout<<(q-p)<<std::endl;
 Buffer<int> b; b.data=p; b.scratch[s]=75;
 std::cout<<b.scratch[s]<<std::endl;
 std::cout<<b.read(s)<<std::endl;
 b.data[s]=31; std::cout<<p[s]<<std::endl;
 return compare(p+s+1,p+s,ctx);
}
int main(){int x=1;void *ctx=&x;int delta=probe(cmp,ctx);std::cout<<delta<<std::endl;std::cout<<peer(55)<<std::endl;return 0;}
"""
LIB = """#include "box.h"
int cmp(const int *a,const int *b,void *ctx){if(!ctx)return 0;return *a-*b;}
int peer(int n){int a[2]; a[0]=0; a[1]=n; Buffer<int> b; b.data=&a[0]; unsigned i=1;return b.read(i);}
"""
EXPECTED = "42\n27\n-3\n27\n42\n27\n27\n3\n75\n27\n31\n11\n55\n"
BAD = [
    ("int f(){int x=0;int *p=&x;return *(p+1.5);}", "指针偏移需要整数"),
    ("int f(){int x=0;int *p=&x;return *(1u-p);}", "指针仅支持整数加法"),
    ("int f(){int x=0;const int *p=&x;unsigned i=0;*(p+i)=3;return 0;}", "E502"),
    ("int f(){int x=0;const int *p=&x;unsigned i=0;*(i+p)=3;return 0;}", "E502"),
]
METHODS = {n: {"fn:Buffer#cls#int::read/2"} for n in ("main", "lib")}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 122)
