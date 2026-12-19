from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage115"
HEADER = """#pragma once
template<class T> class Box { public: T value; T read(){return value;} };
template<typename A,class B> class PairBox { public: A first; B second; int total(){return first+second;} };
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Box<int> b; b.value=7;
 Box<int> c; c.value=40;
 PairBox<int,int> p; p.first=2; p.second=4;
 std::cout<<b.read()<<std::endl;
 std::cout<<peer(35)<<std::endl;
 std::cout<<c.read()<<std::endl;
 std::cout<<p.total()<<std::endl;
 std::cout<<peer(-9)<<std::endl;
 std::cout<<b.read()<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 PairBox<int,int> p; p.first=x; p.second=3;
 Box<int> b; b.value=4;
 return p.total()+b.read();
}
"""
EXPECTED = "7\n42\n40\n6\n-2\n7\n"
BAD = [
    ("template<class T> T f(T x){return x;}", "E681"),
    (
        "template<class T> class Box {public:T x;}; int f(){Box<int,int> b;return 1;}",
        "E713",
    ),
    (
        "template<class T> class Box {public:T x;}; int f(){Box<Unknown> b;return 1;}",
        "E712",
    ),
    ("template<class T,class T> class Box {public:T x;};", "E701"),
]


METHODS = {
    n: {"fn:Box#cls#int::read/1", "fn:PairBox#cls#int,int::total/1"}
    for n in ("main", "lib")
}


def main():
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 115)


if __name__ == "__main__":
    main()
