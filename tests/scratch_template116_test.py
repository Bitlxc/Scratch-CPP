from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage116"
HEADER = """#pragma once
template<class T> class Cell { public: T value; T read(){return value;} };
template<typename A,class B> class Duo { public: A left; B right; A first(){return left;} B last(){return right;} };
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Cell<int> s; s.value=-1;
 Cell<unsigned int> u; u.value=-1;
 Cell<unsigned> alias; alias.value=2147483648u;
 Cell<unsigned char> b; b.value=511;
 Duo<unsigned int,unsigned char> p; p.left=4000000000u; p.right=258;
 Duo<unsigned char,unsigned int> q; q.left=-1; q.right=3000000000u;
 std::cout<<s.read()<<std::endl;
 std::cout<<u.read()<<std::endl;
 std::cout<<alias.read()<<std::endl;
 std::cout<<(int)b.read()<<std::endl;
 std::cout<<p.first()<<std::endl;
 std::cout<<(int)p.last()<<std::endl;
 std::cout<<(int)q.first()<<std::endl;
 std::cout<<q.last()<<std::endl;
 std::cout<<peer(513)<<std::endl;
 std::cout<<peer(-2)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 Cell<unsigned char> b; b.value=x;
 Cell<unsigned int> u; u.value=-1;
 return (int)b.read() + (int)(u.read() >> 31);
}
"""
EXPECTED = "-1\n4294967295\n2147483648\n255\n4000000000\n2\n255\n3000000000\n2\n255\n"
BAD = [
    (
        "template<class T> class X {public:T x;}; int f(){X<unsigned long> b;return 1;}",
        "E712",
    ),
    (
        "template<class T> class X {public:T x;}; int f(){X<unsigned int,int> b;return 1;}",
        "E713",
    ),
    (
        "template<class T,class S> class X {public:T x;}; int f(){X<unsigned char> b;return 1;}",
        "E713",
    ),
    (
        "template<class T,class S> class X {public:T x;}; int f(){X<unsigned int,void> b;return 1;}",
        "E712",
    ),
]
COMMON = {"fn:Cell#cls#u8::read/1", "fn:Cell#cls#u32::read/1"}
METHODS = {
    "lib": COMMON,
    "main": COMMON
    | {"fn:Cell#cls#int::read/1"}
    | {
        f"fn:Duo#cls#{types}::{m}/1"
        for types in ("u32,u8", "u8,u32")
        for m in ("first", "last")
    },
}


def main():
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 116)


if __name__ == "__main__":
    main()
