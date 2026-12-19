"""Hidden friends in a shared class in independently compiled modules."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage140"
HEADER = """#pragma once
class Text {
public:
 char first; char second; char third; int count;
 Text(char c){first=c;count=1;}
 Text(const Text &s, char c){first=s.first;second=s.second;count=s.count+1;if(count==2)second=c;else third=c;}
 friend Text operator+(const Text &s, char c) { return Text(s, c); }
 friend Text operator+(const Text &s, const Text &other) { return s + other.first; }
 friend Text operator+(const Text &s,const char *p);
 friend Text operator+(const char *p,const Text &s);
};
int peer(char c);
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 Text a('C'); Text b=a+'+'; Text c=a+'+'+'+'; Text d('Z'); Text e=a+d;
 std::cout<<a.first<<a.count<<std::endl;
 std::cout<<b.first<<b.second<<b.count<<std::endl;
 std::cout<<c.first<<c.second<<c.third<<std::endl;
 std::cout<<e.first<<e.second<<std::endl;
 std::cout<<peer('!')<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int peer(char c){Text a('X');Text b=a+c;return (int)b.first*100+(int)b.second;}
"""
EXPECTED = "C1\nC+2\nC++\nCZ\n8833\n"
BAD = [
    (
        "class B {public:int x;friend B operator+(const B &s,char c);};int f(){B s; B b=s+'x';return 0;}",
        "E1404",
    ),
    ("class A {public:int x;friend int operator+(const A &a,char c);};", "E1401"),
    ("class A {public:int x;friend A operator+(int a,char c);};", "E1402"),
    (
        "class A {public:int x;friend A operator+(const A &a,char c);friend A operator+(const A &v,char d);};",
        "E1403",
    ),
    (HEADER + "int f(){Text a(65);Text b=a+123;return 0;}", "E621"),
    (HEADER.replace("return Text(s, c);", "return Text(s, 200);"), "E1407"),
]
LOCAL = {"fn:Text::Text#append:char/3", "fn:#friend+Text@Text:char/2", "fn:#friend+Text@Text:Text/2"}
METHODS = {"main": set(), "lib": set()}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 140)
