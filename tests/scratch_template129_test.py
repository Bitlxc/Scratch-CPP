"""Reference identity across units, const aliasing, temporaries and adjacent slots."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage129"
HEADER = """#pragma once
int peer(unsigned &out,const unsigned &seen);
template<class T> class Alias {
public:
 static int change(T &out,const T &seen){out=seen+1u;return (int)seen;}
};
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned x=9;
 std::cout<<peer(x,x)<<std::endl;
 std::cout<<x<<std::endl;
 unsigned a[3];a[0]=77;a[1]=41;a[2]=88;
 int i=1;
 std::cout<<Alias<unsigned>::change(a[i++],a[1])<<std::endl;
 std::cout<<i<<std::endl;
 std::cout<<a[0]<<std::endl;
 std::cout<<a[1]<<std::endl;
 std::cout<<a[2]<<std::endl;
 std::cout<<peer(x,99u)<<std::endl;
 std::cout<<x<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(unsigned &out,const unsigned &seen){return Alias<unsigned>::change(out,seen);}
"""
EXPECTED = "10\n10\n42\n2\n77\n42\n88\n99\n100\n"
BAD = [
    (HEADER + "int f(){unsigned x=2;return peer(7u,x);}", "E1297"),
    (HEADER + "int f(){const unsigned x=2;return peer(x,x);}", "E1295"),
    (HEADER + "int f(){int x=2;return peer(x,3u);}", "E1297"),
    (
        HEADER
        + "int f(unsigned &out,unsigned &seen);int f(unsigned &out,const unsigned &seen);",
        "E1292",
    ),
]
METHODS = {
    n: {"fn:Alias#cls#u32::change$_mr129:u32_cr129:u32$int/2"} for n in ("main", "lib")
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 129)
