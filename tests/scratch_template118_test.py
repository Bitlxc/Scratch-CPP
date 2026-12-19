"""Independent instantiations must parse the same unsigned declarations twice."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage118"
HEADER = """#pragma once
template<class T> class Range {
public:
 T value;
 unsigned _size;
 unsigned int _capacity, limit;
 unsigned char tag;
 unsigned size() const {return _size;}
 unsigned int capacity() const {return _capacity;}
 unsigned char code() const {return tag;}
 void set(unsigned n){_size=n;}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 int x=17;
 Range<int> a; Range<void*> b;
 a.value=-7; a._size=4294967295u; a._capacity=2147483648u; a.limit=4000000000u; a.tag=511;
 b.value=&x; b.set(3000000000u); b._capacity=37; b.tag=258;
 std::cout<<a.value<<std::endl;
 std::cout<<a.size()<<std::endl;
 std::cout<<a.capacity()<<std::endl;
 std::cout<<a.limit<<std::endl;
 std::cout<<(int)a.code()<<std::endl;
 std::cout<<(b.value==&x)<<std::endl;
 std::cout<<b.size()<<std::endl;
 std::cout<<b.capacity()<<std::endl;
 std::cout<<(int)b.code()<<std::endl;
 std::cout<<peer(260)<<std::endl;
 std::cout<<a.size()<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 Range<int> r; r.set(2147483648u); r.tag=x;
 return (int)(r.size() >> 31)+(int)r.code();
}
"""
EXPECTED = (
    "-7\n4294967295\n2147483648\n4000000000\n255\n1\n3000000000\n37\n2\n5\n4294967295\n"
)
BAD = [
    ("class C{public:unsigned long n;};", "E1181"),
    ("class C{public:unsigned short read(){return 0;}};", "E1181"),
    ("class C{public:unsigned int ;};", "E1182"),
    ("class C{public:unsigned char *p;};", "E1182"),
]
METHODS = {
    unit: {
        f"fn:Range#cls#{typ}::{method}"
        for typ in types
        for method in ("size/1", "capacity/1", "code/1", "set/2")
        if (unit, typ, method)
        not in {("lib", "int", "capacity/1"), ("main", "int", "set/2")}
    }
    for unit, types in [("main", ("int", "vptr")), ("lib", ("int",))]
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 118)
