"""Static member functions, class constants, two COFF units and native/VM parity."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright,inspect_obj
from pathlib import Path
import json,tempfile,ctypes
OUT=ROOT/'out/static96';OUT.mkdir(parents=True,exist_ok=True)
header='''#ifndef META96_H
#define META96_H
#include <string>
struct Release {
 static std::string label(){return std::string(Release::NAME)+":"+MAJOR+"."+Release::MINOR;}
 static int scale(int x){return x*3+1;}
 static constexpr const char * NAME="foo" "bar";
 static constexpr const char * MAJOR="8";
 static constexpr const char * MINOR="2";
};
struct Other {
 static constexpr const char * NAME="other";
 static int scale(int x){return x+2;}
};
std::string helper();
#endif
'''
main='''#include <iostream>
#include "meta96.h"
int main(){
 std::cout<<Release::label()<<std::endl;
 std::cout<<Release::scale(7)<<std::endl;
 std::cout<<Other::scale(7)<<std::endl;
 std::cout<<Other::NAME<<std::endl;
 std::cout<<helper()<<std::endl;return 0;
}
'''
helper='''#include "meta96.h"
std::string helper(){return Release::label()+"!";}
'''
def run():
 ctypes.windll.kernel32.SetErrorMode(3)
 result={'passed':False,'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[]}
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'build',result['cases'])
  try:
   for f,text in [('meta96.h',header),('main.cpp',main),('lib.cpp',helper)]:
    (w.files/f).write_text(text,encoding='utf8');(OUT/f).write_text(text,encoding='utf8')
   expect='foobar:8.2\n22\n9\nother\nfoobar:8.2!\n'
   image=w.build('coff main lib',expect);(OUT/'Static96.exe').write_bytes(image);result['image']=sha(image)
   result['objects']={n:inspect_obj((w.files/(n+'.obj')).read_bytes()) for n in ('main','lib')}
   for src,error in [('static int f(){return this;}','E966'),('static constexpr const char * N=42;','E964'),('static constexpr const char * N="a";static constexpr const char * N="b";','E961'),('static int f();','E962')]:
    (w.files/'reject.cpp').write_text('struct A{'+src+'};int main(){return 0;}',encoding='utf8');w.build('coff reject',error=error)
   result['passed']=True
  finally:
   (OUT/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');w.close();b.close()
if __name__=='__main__':run()
