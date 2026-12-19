"""Compare stream routing, formatting, cross-TU returns and error recovery."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import json,tempfile,ctypes
OUT=ROOT/'out/streams98';OUT.mkdir(parents=True,exist_ok=True)
header='''#ifndef ROUTE_H
#define ROUTE_H
#include <iostream>
#include <iomanip>
#include <string>
struct Trace {
 struct Kind {enum Type {BAD=1,OK=2};};
 static std::ostream & open(Trace::Kind::Type k){
  std::string text=(k==Trace::Kind::BAD ? "BAD":"OK");
  std::ostream * p=(k<=Trace::Kind::BAD ? &std::cerr : &std::cout);
  *p << std::left << std::setw(6) << text << ": ";
  return *p;
 }
 static Kind::Type level;
};
std::ostream & route(int x);
#endif
'''
lib='''#include "route.h"
Trace::Kind::Type Trace::level=Trace::Kind::OK;
std::ostream & route(int x){return x ? std::cout : std::cerr;}
'''
main='''#include "route.h"
int main(){
 Trace::open(Trace::level)<<42<<std::endl;
 Trace::open(Trace::Kind::BAD)<<"failed"<<std::endl;
 std::ostream & dest=route(1);
 dest << std::right << std::setw(5) << -7 << '!' << std::endl;
 route(0)<<"warn"<<std::endl;
 return 0;
}
'''
def run():
 ctypes.windll.kernel32.SetErrorMode(3)
 result={'passed':False,'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[]}
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'build',result['cases'])
  try:
   for f,text in [('route.h',header),('main.cpp',main),('lib.cpp',lib)]:
    (w.files/f).write_text(text,encoding='utf8');(OUT/f).write_text(text,encoding='utf8')
   image=w.build('coff main lib','OK    : 42\n   -7!\n',stderr='BAD   : failed\nwarn\n',terminal='OK    : 42\nBAD   : failed\n   -7!\nwarn\n');(OUT/'Streams98.exe').write_bytes(image);result['image']=sha(image)
   for src,code in [('std::ostream &f(){return 7;}','E981'),('int f(){std::ostream *p=std::cout;return 0;}','E981'),('int f(){std::ostream &s=std::cout;s<<std::setw(4097)<<3;return 0;}','E982')]:
    (w.files/'reject.cpp').write_text('#include <iostream>\n'+src+'int main(){return 0;}',encoding='utf8');w.build('coff reject',error=code)
   result['passed']=True
  finally:
   (OUT/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');w.close();b.close()
if __name__=='__main__':run()
