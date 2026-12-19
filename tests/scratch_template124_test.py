"""Unreferenced dependent expressions must not poison independent TUs."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage124"
HEADER = """#pragma once
template<class T> class Box {
public:
 T value;
 T read(){return value;}
 T twice(){return read()+read();}
 T unused(){return value.Compare(value);}
 static T helper(T x){return x+1;}
 static T invalid(T x){return x.Compare(x);}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Box<int> a; a.value=21;
 std::cout<<a.twice()<<std::endl;
 std::cout<<a.twice()<<std::endl;
 std::cout<<peer(8)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){return Box<int>::helper(x);}
"""
EXPECTED = "42\n42\n9\n"
BAD = [
    (HEADER + "int f(){Box<int> a;return a.unused();}", "E1242"),
    (HEADER + "int f(){return Box<int>::invalid(5);}", "E1242"),
]
METHODS = {
    "main": {"fn:Box#cls#int::twice/1", "fn:Box#cls#int::read/1"},
    "lib": {"fn:Box#cls#int::helper$_int$int/1"},
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 124)
