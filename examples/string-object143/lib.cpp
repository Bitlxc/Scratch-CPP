#include "box.h"
int peer(char *p){AString s;s._chars=p;AString m=s.Mid(2,1);AString l=s.Left(1);return (int)m.a*100+(int)l.a;}
