from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage117"
HEADER = """#pragma once
template<class T> class Holder {public: int before; T value; int after; T read(){return value;} void put(T x){value=x;} };
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 int a=12; int b=24;
 Holder<void *> h; h.before=123; h.after=456;
 h.value=nullptr;
 std::cout<<(h.read()==nullptr)<<std::endl;
 h.value=&a;
 void *p=h.read();
 std::cout<<(p==&a)<<std::endl;
 std::cout<<(p!=&b)<<std::endl;
 h.put(&b);
 std::cout<<(h.value==&b)<<std::endl;
 std::cout<<(h.read()!=p)<<std::endl;
 std::cout<<h.before<<std::endl;
 std::cout<<h.after<<std::endl;
 h.put(nullptr);
 if(h.read()!=nullptr) return 8;
 if(!p) return 9;
 p=nullptr;
 std::cout<<(p==nullptr)<<std::endl;
 std::cout<<peer(75)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){
 Holder<void*> h; h.put(&x);
 if(h.read()==&x) return x;
 return -1;
}
"""
EXPECTED = "1\n1\n1\n1\n1\n123\n456\n1\n75\n"
BAD = [
    ("int f(){void *p=nullptr;return *p;}", "E1174"),
    (
        "template<class T> class H {public:T get(){return 9;}}; int f(){H<void*> h;h.get();return 0;}",
        "E1171",
    ),
    (
        "template<class T> class H {public:void put(T p){}}; int f(){H<void*> h;h.put(9);return 0;}",
        "E1171",
    ),
    ("int f(){const int x=1;void *p=&x;return 0;}", "E1172"),
    ("int f(){void *p=17;return 0;}", "E1171"),
    ("int f(){void *p=nullptr;return p+1;}", "E1173"),
    ("template<class T> class A{public:T v;}; int f(){A<void> a;return 0;}", "E712"),
]
METHODS = {
    n: {"fn:Holder#cls#vptr::read/1", "fn:Holder#cls#vptr::put/2"}
    for n in ("main", "lib")
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 117)
