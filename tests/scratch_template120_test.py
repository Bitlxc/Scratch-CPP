from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage120"
HEADER = """#pragma once
template<class T> class Ops {
public:
 static int twice(int x){return x+x;}
 static int score(int x, int y){return twice(x)-y;}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 std::cout<<Ops<int>::twice(21)<<std::endl;
 std::cout<<Ops<int>::score(-3,7)<<std::endl;
 std::cout<<peer(35)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){return Ops<int>::score(x,3);}
"""
EXPECTED = "42\n-13\n67\n"
BAD = [
    ("class S{public:static int x(){return this->x();}};", "E966"),
    ("class S{public:static int x() const {return 1;}};", "E962"),
]
METHODS = {
    n: {"fn:Ops#cls#int::twice$_int$int/1", "fn:Ops#cls#int::score$_int_int$int/2"}
    for n in ("main", "lib")
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 120)
