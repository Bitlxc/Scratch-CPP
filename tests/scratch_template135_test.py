"""Template body needs a complete class only when instantiated."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage135"
HEADER = """#pragma once
class Deferred;
template<class T> class Reader {
public:
 int read(const T &item){return item.get();}
 int copy(T &dst,const T &src){dst.set(src.get()+1);return dst.get();}
};
typedef Reader<Deferred> DeferredReader;
class Deferred {
public:
 int pad=71;
 int n;
 int get() const {return n;}
 void set(int x){n=x;}
};
class Later {
public:
 int n;
 int get() const {return n+3;}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Deferred a;Deferred b;a.n=7;b.n=41;
 DeferredReader first;const Deferred &src=b;
 std::cout<<first.copy(a,src)<<std::endl;
 std::cout<<first.read(a)<<std::endl;
 std::cout<<a.pad<<std::endl;
 Later z;z.n=12;Reader<Later> other;
 std::cout<<other.read(z)<<std::endl;
 std::cout<<peer(50)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){Deferred a;a.n=x;Reader<Deferred> r;return r.copy(a,a);}
"""
EXPECTED = "42\n42\n71\n15\n51\n"
BAD = [
    ("class Pending; int f(const Pending &p){return p.get();}", "E1353"),
    (HEADER + "int f(){DeferredReader r;Later x;return r.read(x);}", "E1313"),
    (
        HEADER
        + "int f(){DeferredReader r;Deferred x;const Deferred &y=x;return r.copy(y,x);}",
        "E1314",
    ),
    (HEADER + "typedef Reader<Unknown> Bad;", "E1311"),
    ("typedef int Name; class Name;", "E1352"),
]


def method(c, m):
    return f"fn:Reader#cls#{c}::{m}/" + ("2" if m == "read" else "3")


METHODS = {
    "main": {
        method("Deferred", "copy"),
        method("Deferred", "read"),
        method("Later", "read"),
    },
    "lib": {method("Deferred", "copy")},
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 135)
