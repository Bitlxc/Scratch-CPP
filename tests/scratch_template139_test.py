"""Borrow caller buffers through inline pointer fields and verify the neighboring guards."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage139"
HEADER = """#pragma once
class Buffers {
public:
 int before=71;
 char *text;
 unsigned length;
 wchar_t *wide;
 int after=72;
 void bind(char *p,wchar_t *q){text=p;wide=q;length=2;}
 void change(){text[0]=90;wide[0]=937;}
 int get() const {return (int)text[0]+(int)wide[0];}
};
int peer(char *p,wchar_t *q);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 char a[4];a[0]=75;a[1]=65;a[2]=0;a[3]=76;
 wchar_t b[4];b[0]=73;b[1]=66;b[2]=0;b[3]=74;
 Buffers obj;obj.text=a+1;obj.wide=b+1;obj.length=1;
 std::cout<<obj.get()<<std::endl;
 obj.text[0]=88;obj.wide[0]=20013;
 std::cout<<(int)a[1]<<std::endl;
 std::cout<<(int)b[1]<<std::endl;
 std::cout<<peer(obj.text,obj.wide)<<std::endl;
 std::cout<<(int)obj.text[0]<<std::endl;
 std::cout<<(int)obj.wide[0]<<std::endl;
 std::cout<<obj.before<<std::endl;
 std::cout<<obj.length<<std::endl;
 std::cout<<obj.after<<std::endl;
 std::cout<<(int)a[0]<<(int)a[2]<<(int)a[3]<<std::endl;
 std::cout<<(int)b[0]<<(int)b[2]<<(int)b[3]<<std::endl;
 obj.text=nullptr;obj.wide=nullptr;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(char *p,wchar_t *q){Buffers local;local.bind(p,q);local.change();return local.get();}
"""
EXPECTED = "131\n88\n20013\n1027\n90\n937\n71\n1\n72\n75076\n73074\n"
BAD = [
    (HEADER + "int f(const char *p){Buffers x;x.text=p;return 0;}", "E1391"),
    (HEADER + "int f(char *p){Buffers x;x.wide=p;return 0;}", "E1391"),
    (HEADER + "int f(wchar_t *p){Buffers x;x.text=p;return 0;}", "E1391"),
    (HEADER + "int f(){Buffers x;const Buffers &r=x;r.text=nullptr;return 0;}", "E501"),
]
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 139)
