"""Class alias chains must retain the original specialization and method symbols."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage130"
HEADER = """#pragma once
template<class T> class Range {
public:
 T *items;
 T* data(){return items;}
 const T* view() const {return items;}
 static int twice(int n){return n+n;}
};
typedef Range<unsigned> Words;
typedef Words Values;
using Table = Values;
typedef Range<unsigned> Words;
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned a[3];a[0]=77;a[1]=9;a[2]=88;
 Table r;r.items=a;
 const Words& c=r;
 r.data()[1]=4294967295u;
 std::cout<<c.view()[1]<<std::endl;
 std::cout<<a[0]<<std::endl;
 std::cout<<a[2]<<std::endl;
 std::cout<<Values::twice(17)<<std::endl;
 std::cout<<peer(23)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 unsigned a[2];a[0]=x;a[1]=7;
 Range<unsigned> raw;raw.items=a;
 const Table& r=raw;
 return Range<unsigned>::twice((int)r.view()[0]);
}
"""
EXPECTED = "4294967295\n77\n88\n34\n46\n"
BAD = [
    (HEADER + "typedef int Words;", "E1302"),
    (HEADER + "typedef Range<bool> Words;", "E1302"),
    (HEADER + "using Values = Range<bool>;", "E1302"),
    (HEADER + "int f(){Table r;const Words& c=r;c.data()[0]=1;return 0;}", "E551"),
    ("typedef WordList Broken;", "E1033"),
]
COMMON = {"fn:Range#cls#u32::view#ptr127#ro/1", "fn:Range#cls#u32::twice$_int$int/1"}
METHODS = {"main": COMMON | {"fn:Range#cls#u32::data#ptr127#rw/1"}, "lib": COMMON}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 130)
