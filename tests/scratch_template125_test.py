"""Exercise typed pointers through fields, methods and independent backing arrays."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage125"
HEADER = """#pragma once
template<class T> class View {
public:
 int before; T *data; int after;
 T get(unsigned i){return data[i];}
};
int peer(int x);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 unsigned int u[3]; u[0]=7;u[1]=9;u[2]=11;
 View<unsigned int> a; a.before=12; a.after=34;a.data=u;a.data[1]=4294967295u;
 std::cout<<u[0]<<std::endl;std::cout<<a.get(1)<<std::endl;std::cout<<u[2]<<std::endl;
 std::cout<<a.before+a.after<<std::endl;
 unsigned char bytes[3];bytes[0]=5;bytes[1]=6;bytes[2]=8;
 View<unsigned char> b;b.data=bytes;b.data[1]=511;
 std::cout<<(int)b.get(1)<<std::endl;std::cout<<(int)bytes[2]<<std::endl;
 bool flags[3];flags[0]=false;flags[1]=false;flags[2]=true;
 View<bool> c;c.data=flags;c.data[1]=9;
 std::cout<<(int)c.get(1)<<std::endl;std::cout<<(int)flags[2]<<std::endl;
 int x=10;int y=20;void *p[3];p[0]=&x;p[1]=nullptr;p[2]=&y;
 View<void*> d;d.data=p;d.data[1]=&y;
 std::cout<<(d.get(1)==&y)<<std::endl;std::cout<<(p[0]==&x)<<std::endl;
 d.data[1]=nullptr;std::cout<<(d.data[1]==nullptr)<<std::endl;std::cout<<(p[2]==&y)<<std::endl;
 std::cout<<peer(35)<<std::endl;return 0;
}
"""
LIB = """#include "box.h"
int peer(int x){unsigned int a[2];a[0]=x;a[1]=7;View<unsigned> v;v.data=a;return (int)v.get(0)+(int)v.get(1);}
"""
EXPECTED = "7\n4294967295\n11\n46\n255\n8\n1\n1\n1\n1\n1\n1\n42\n"
BAD = [
    (HEADER + "int f(){View<bool> v;unsigned int u[2];v.data=u;return 0;}", "E1255"),
    (HEADER + "int f(){View<unsigned> v;v.data[1.5]=2;return 0;}", "E1253"),
    (HEADER + "int f(){View<void*> v;v.data[0]=3;return 0;}", "E1171"),
]
METHODS = {
    n: {f"fn:View#cls#{t}::get/2" for t in ts}
    for n, ts in [("main", ("u32", "u8", "bool", "vptr")), ("lib", ("u32",))]
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 125)
