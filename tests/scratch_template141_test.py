"""Convert a const object to a borrowed substring across translation units."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage141"
HEADER = """#pragma once
class View {
public:
 char *data;
 operator const char *() const {return data+1;}
};
int readAt(const char *p,int pos);
int second(int pos,const char *p);
int peer(char *p);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 char a[5];a[0]=35;a[1]=65;a[2]=66;a[3]=0;a[4]=90;
 View v;v.data=a;const View &r=v;
 std::cout<<readAt(v,0)<<std::endl;
 std::cout<<second(1,r)<<std::endl;
 std::cout<<readAt(r,2)<<std::endl;
 a[1]=88;
 std::cout<<readAt(r,0)<<std::endl;
 std::cout<<peer(a)<<std::endl;
 std::cout<<(int)a[0]<<(int)a[4]<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int readAt(const char *p,int pos){return (int)p[pos];}
int second(int pos,const char *p){return (int)p[pos];}
int peer(char *p){View x;x.data=p;return readAt(x,0)*100+second(1,x);}
"""
EXPECTED = "65\n66\n0\n88\n8866\n3590\n"
BAD = [
    (HEADER.replace("operator const char", "operator char"), "E1411"),
    (HEADER.replace("() const", "(int i) const"), "E1412"),
    (HEADER.replace("() const", "()"), "E1412"),
    (HEADER.replace("return data+1;", "return 17;"), "E1062"),
    (
        HEADER.replace(
            "operator const",
            "operator const char *() const {return data;} operator const",
        ),
        "E1413",
    ),
    (HEADER + "int mutate(char *p);int f(){View v;return mutate(v);}", "E801"),
    (HEADER + "int f(){View v;v.data=v;return 0;}", "E1391"),
]
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 141)
