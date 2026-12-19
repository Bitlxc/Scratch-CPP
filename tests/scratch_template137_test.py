"""Run the pinned upstream loops verbatim on bounded byte and word arrays."""

from tests.template_objects import ROOT, run_objects
from tests.bench_7zr import SRC

OUT = ROOT / "out/stage137"
HEADER = """#pragma once
void MyStringCopy(char *dest,const char *src);
void MyStringCopy(wchar_t *dest,const wchar_t *src);
int cursor(char *dest,const char *src);
int narrowed(char *dest);
"""
# The compiler sees the unmodified function text, including the empty body.
source = (SRC / "CPP/Common/MyString.h").read_text(encoding="utf-8-sig")


def original(signature):
    start = source.index(signature)
    return source[start : source.index("\n}", start) + 2] + "\n"


LIB = (
    '#include "box.h"\n'
    + original("inline void MyStringCopy(char *dest, const char *src)")
    + original("inline void MyStringCopy(wchar_t *dest, const wchar_t *src)")
    + """
int cursor(char *dest,const char *src){
 while ((*dest++ = *src++) != 0);
 return dest[0]*100+src[0];
}
int narrowed(char *dest){int n=(*dest++ = 257);return n+dest[0];}
"""
)
MAIN = """#include <iostream>
#include "box.h"
int main(){
 char a[8];a[0]=71;a[1]=99;a[2]=99;a[3]=99;a[4]=72;a[5]=81;
 const char *p="AB";
 MyStringCopy(a+1,p);
 std::cout<<(int)a[0]<<std::endl;
 std::cout<<(int)a[1]<<std::endl;
 std::cout<<(int)a[2]<<std::endl;
 std::cout<<(int)a[3]<<std::endl;
 std::cout<<(int)a[4]<<std::endl;
 const char *empty="";MyStringCopy(a+1,empty);
 std::cout<<(int)a[1]<<std::endl;
 std::cout<<(int)a[2]<<std::endl;
 const char *sentinel="XY\\0Z";
 std::cout<<cursor(a+1,sentinel)<<std::endl;
 std::cout<<narrowed(a+1)<<std::endl;
 std::cout<<(int)a[1]<<std::endl;
 wchar_t w[5];w[0]=75;w[1]=9;w[2]=9;w[3]=9;w[4]=76;
 const wchar_t *q=L"AZ";MyStringCopy(w+1,q);
 std::cout<<(int)w[0]<<std::endl;
 std::cout<<(int)w[1]<<std::endl;
 std::cout<<(int)w[2]<<std::endl;
 std::cout<<(int)w[3]<<std::endl;
 std::cout<<(int)w[4]<<std::endl;
 return 0;
}
"""
EXPECTED = "71\n65\n66\n0\n72\n0\n66\n7290\n90\n1\n75\n65\n90\n0\n76\n"
BAD = [
    ("int f(const char *p){return (*p++=1);}", "E1371"),
    ("int f(const wchar_t *p){return (*p++=1);}", "E1371"),
    ("int f(char *p){return (*p++=nullptr);}", "E1372"),
]
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 137)
