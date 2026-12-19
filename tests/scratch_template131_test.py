"""Cross-unit object references and two distinct specializations with the same API."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage131"
HEADER = """#pragma once
class Meter {
public:
 int value;
 int read() const {return value;}
 void write(int n){value=n;}
};
class Offset {
public:
 int pad;
 int value;
 int read() const {return value+2;}
 void write(int n){value=n;}
};
template<class T> class Change {
public:
 static int apply(T &out,const T &seen){out.write(seen.read()+1);return seen.read();}
};
typedef Change<Meter> MeterOp;
int peer(Meter &out,const Meter &seen);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Meter a;a.value=9;
 std::cout<<peer(a,a)<<std::endl;
 std::cout<<a.value<<std::endl;
 Meter b;b.value=41;const Meter &src=b;
 std::cout<<MeterOp::apply(a,src)<<std::endl;
 std::cout<<a.value<<std::endl;
 Offset other;other.pad=77;other.value=12;
 std::cout<<Change<Offset>::apply(other,other)<<std::endl;
 std::cout<<other.value<<std::endl;
 std::cout<<other.pad<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(Meter &out,const Meter &seen){return Change<Meter>::apply(out,seen);}
"""
EXPECTED = "10\n10\n41\n42\n17\n15\n77\n"
BAD = [
    (HEADER + "int f(){Meter a;Offset b;return peer(a,b);}", "E1313"),
    (HEADER + "int f(){Meter a;const Meter &b=a;return peer(b,a);}", "E1314"),
    (HEADER + "typedef Change<Missing> Invalid;", "E1311"),
    (HEADER + "int f(){Meter a;return peer(a,7);}", "E1313"),
]


def method(c):
    return f"fn:Change#cls#{c}::apply$_obj0:{c}_obj1:{c}$int/2"


METHODS = {"main": {method("Meter"), method("Offset")}, "lib": {method("Meter")}}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 131)
