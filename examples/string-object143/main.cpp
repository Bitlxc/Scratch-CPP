#include <iostream>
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
