#pragma once
class AString {
public:
 char *_chars;
 unsigned length;
 char a;char b;char c;
 AString(){}
 AString(unsigned n,const char *p){length=n;if(n>0)a=p[0];if(n>1)b=p[1];if(n>2)c=p[2];}
 AString(unsigned n,const AString &s){length=n;if(n>0)a=s._chars[0];if(n>1)b=s._chars[1];if(n>2)c=s._chars[2];}
  AString Mid(unsigned startIndex, unsigned count) const { return AString(count, _chars + startIndex); }
  AString Left(unsigned count) const { return AString(count, *this); }
};
int peer(char *p);
