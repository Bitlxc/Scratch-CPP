"""Two adjacent embedded objects, calls through const, and reverse destruction."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage132"
HEADER = """#pragma once
template<class T> class Cell {
public:
 int value=3;
 int guard=71;
 Cell(){std::cout<<value<<std::endl;}
 ~Cell(){std::cout<<value<<std::endl;}
 void set(int n){value=n;}
 int read() const {return value;}
};
typedef Cell<int> Unit;
class Pair {
public:
 int before=70;
 Unit left;
 Unit right;
 int after=72;
 Pair(){std::cout<<90<<std::endl;}
 ~Pair(){std::cout<<91<<std::endl;}
 void fill(int n){left.set(n);right.set(n+1);}
 int total() const {return left.read()+right.read();}
};
int peer(int n);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Pair box;box.fill(10);
 const Pair &r=box;
 r.left.read();
 std::cout<<r.total()<<std::endl;
 box.left.set(21);
 box.right.value=22;
 std::cout<<r.left.read()<<std::endl;
 std::cout<<r.right.value<<std::endl;
 std::cout<<r.before<<std::endl;
 std::cout<<r.left.guard<<std::endl;
 std::cout<<r.after<<std::endl;
 std::cout<<peer(30)<<std::endl;
 return 0;
}
"""
LIB = """#include <iostream>
#include "box.h"
int peer(int n){Pair p;p.fill(n);return p.total();}
"""
EXPECTED = "3\n3\n90\n21\n21\n22\n70\n71\n72\n3\n3\n90\n91\n31\n30\n61\n91\n22\n21\n"
BAD = [
    ("class Self{public:Self x;};", "E1321"),
    (
        "#include <iostream>\n"
        + HEADER
        + "int f(){Pair p;const Pair &r=p;r.left.set(2);return 0;}",
        "E551",
    ),
    (
        "#include <iostream>\n"
        + HEADER
        + "int f(){Pair p;const Pair &r=p;r.left.value=2;return 0;}",
        "E501",
    ),
    ("class A{public:int x;};class B{public:A a;A a;};", "E1323"),
]
TYPE = "Cell#cls#int"
METHODS = {
    n: {f"fn:{TYPE}::{m}" for m in [TYPE + "/1", "~" + TYPE + "/1", "set/2", "read/1"]}
    for n in ["main", "lib"]
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 132)
