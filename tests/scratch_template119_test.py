"""Pointee constness, independent receiver qualification and real address use."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage119"
HEADER = """#pragma once
template<class T> class Span {
public:
 T *items;
 unsigned count;
 const T* view() const {return items;}
 T* write() {return items;}
 T* raw() const {return items;}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 int a[3]; a[0]=7; a[1]=42; a[2]=-9;
 Span<int> s; s.items=&a[0]; s.count=3;
 const Span<int>& c=s;
 const int *p=c.view();
 std::cout<<p[1]<<std::endl;
 std::cout<<*c.view()<<std::endl;
 int *q=s.write(); q[1]=61;
 std::cout<<p[1]<<std::endl;
 *c.raw()=33;
 std::cout<<a[0]<<std::endl;
 std::cout<<*(s.view()+2)<<std::endl;
 std::cout<<s.count<<std::endl;
 std::cout<<peer(75)<<std::endl;
 s.items=nullptr;
 std::cout<<(s.view()==nullptr)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 Span<int> s; s.items=&x; *s.write()=x+2;
 return *s.view();
}
"""
EXPECTED = "42\n7\n61\n33\n-9\n3\n77\n1\n"
BASE = "template<class T> class S{public:T* p;const T* r() const{return p;} T* w(){return p;}}; int f(){S<int> s;"
BAD = [
    (BASE + "*s.r()=1;return 0;}", "E502"),
    (BASE + "int *p=s.r();return 0;}", "E503"),
    (BASE + "const S<int>& c=s; *c.w()=5;return 0;}", "E551"),
    ("class C{public:int* f(){return 5;}};", "E1191"),
    ("class C{public:int* f(){const int x=1;return &x;}};", "E1192"),
    (BASE + "*(s.r()+1)=2;return 0;}", "E502"),
]
METHODS = {
    n: {
        "fn:Span#cls#int::" + m + "/1"
        for m in (("view", "write", "raw") if n == "main" else ("view", "write"))
    }
    for n in ("main", "lib")
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 119)
