"""Sort two pointer slots via an external comparator, including unnamed ABI slots."""

from tests.template_objects import ROOT, run_objects

OUT = ROOT / "out/stage134"
HEADER = """#pragma once
int byPresence(void *const *,void *const *,void *);
int position(int,void *,int,int,int tail);
template<class T> class Slots {
public:
 static int reorder(T *p,int (*cmp)(void *const *,void *const *,void *),void *ctx){
  int result=cmp(p,p+1,ctx);
  if(result>0){void *tmp=p[0];p[0]=p[1];p[1]=tmp;}
  return result;
 }
};
"""
MAIN = """#include <iostream>
#include "box.h"
int main(){
 int x=11;int y=22;void *ctx=&x;
 void *a[4];a[0]=&y;a[1]=&x;a[2]=nullptr;a[3]=&y;
 std::cout<<Slots<void*>::reorder(a+1,byPresence,ctx)<<std::endl;
 std::cout<<(a[0]==&y)<<std::endl;
 std::cout<<(a[1]==nullptr)<<std::endl;
 std::cout<<(a[2]==&x)<<std::endl;
 std::cout<<(a[3]==&y)<<std::endl;
 std::cout<<Slots<void*>::reorder(a+1,&byPresence,ctx)<<std::endl;
 std::cout<<position(2,ctx,7,11,41)<<std::endl;
 return 0;
}
"""
LIB = """#include "box.h"
int byPresence(void *const *a,void *const *b,void * /* ignored */){
 if(a[0]==nullptr){if(b[0]==nullptr)return 0;return -1;}
 if(b[0]==nullptr)return 1;
 return 0;
}
int position(int x,void *,int y,int,int tail){return x+y+tail;}
"""
EXPECTED = "1\n1\n1\n1\n1\n-1\n50\n"
BAD = [
    (
        "int writable(void **p){return 1;}int outer(void *const *q){return writable(q+1);}",
        "E503",
    ),
    ("int f(void *const *p){p[0]=nullptr;return 0;}", "E502"),
    ("int f(void **const p,void **q){p=q;return 0;}", "E501"),
    ("int f(void ***p){return 0;}", "E1342"),
    ("int f(void **p){return 0;}int g(void *const *q){return f(q);}", "E503"),
    ("int f(void *const *p,void *const *p){return 0;}", "重复声明"),
]
METHODS = {
    "main": {"fn:Slots#cls#vptr::reorder$_pv125_cbvptr128_vptr$int/3"},
    "lib": set(),
}
if __name__ == "__main__":
    run_objects(OUT, HEADER, MAIN, LIB, EXPECTED, BAD, METHODS, 134)
