"""Exercise upstream Mid and Left in a bounded, independently compiled fixture."""

from tests.bench_7zr import SRC
from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage143"
METHOD_TEXT = "\n".join(
    (SRC / "CPP/Common/MyString.h")
    .read_text(encoding="utf-8-sig")
    .splitlines()[417:419]
)
HEADER = (
    """#pragma once
class AString {
public:
 char *_chars;
 unsigned length;
 char a;char b;char c;
 AString(){}
 AString(unsigned n,const char *p){length=n;if(n>0)a=p[0];if(n>1)b=p[1];if(n>2)c=p[2];}
 AString(unsigned n,const AString &s){length=n;if(n>0)a=s._chars[0];if(n>1)b=s._chars[1];if(n>2)c=s._chars[2];}
"""
    + METHOD_TEXT
    + """
};
int peer(char *p);
"""
)
MAIN = """#include <iostream>
#include "box.h"
int main(){
 char buf[7];buf[0]=35;buf[1]=65;buf[2]=66;buf[3]=67;buf[4]=68;buf[5]=0;buf[6]=90;
 AString s;s._chars=buf+1;const AString &r=s;
 unsigned start=1;unsigned count=3;
 AString m=r.Mid(start,count);AString l=s.Left(2);
 AString z=r.Mid(4,0);
 std::cout<<m.a<<m.b<<m.c<<m.length<<std::endl;
 std::cout<<l.a<<l.b<<l.length<<std::endl;
 std::cout<<z.length<<(int)z.a<<std::endl;
 std::cout<<(int)s._chars[0]<<(int)s._chars[3]<<std::endl;
 buf[2]=88;
 std::cout<<m.a<<l.b<<(int)buf[2]<<std::endl;
 std::cout<<peer(buf+1)<<std::endl;
 std::cout<<(int)buf[0]<<(int)buf[5]<<(int)buf[6]<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(char *p){AString s;s._chars=p;AString m=s.Mid(2,1);AString l=s.Left(1);return (int)m.a*100+(int)l.a;}
"""
EXPECTED = "BCD3\nAB2\n00\n6568\nBB88\n6765\n35090\n"
BAD = [
    (HEADER + "int f(){AString s;AString x=s.Mid(1);return 0;}", "E661"),
    (HEADER + "int f(){AString s;AString x=s.Left(1.5);return 0;}", "E661"),
    (HEADER.replace("count, _chars + startIndex", "count, 42"), "E1433"),
    (HEADER.replace("count, *this", "1.5, *this"), "E1432"),
    (
        HEADER.replace(
            "AString(){}", "AString(){} AString(unsigned n,const char *p){}"
        ),
        "E1431",
    ),
    (
        HEADER.replace("Left(unsigned count) const", "Left(unsigned count)")
        + "int f(){AString s;const AString &r=s;AString l=r.Left(1);return 0;}",
        "E551",
    ),
]
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 143)
