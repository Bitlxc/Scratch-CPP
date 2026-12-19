"""Use two COFF units and a source-free relink to exercise borrowed pointer results."""
from tests.scratch_multi88_test import ROOT,Workspace,sha,sync_playwright
from pathlib import Path
import tempfile,json
OUT=ROOT/'out/stage106'
HEADER='''#pragma once
typedef unsigned int Word;
Word parse(const char *s, const char **end) throw();
char *finish(char *s) throw();
const char *tail(const char *s);
'''
LIB='''#include "parse.h"
Word parse(const char *s,const char **end) throw(){
 Word n=0;
 while(*s>='0' && *s<='9'){n=n*10+(*s-'0');s++;}
 *end=s;return n;
}
char *finish(char *s) throw(){while(*s){s++;}return s;}
const char *tail(const char *s){return s+1;}
'''
MAIN='''#include <iostream>
#include "parse.h"
int main(){
 const char *s="4294967295!rest";
 const char *stop="none";
 Word n=parse(s,&stop);
 std::cout<<n<<":"<<*stop<<":"<<tail(stop)<<std::endl;
 char text[16]="ok";
 char *p=finish(text);*p='!';p++;*p=0;
 std::cout<<text<<std::endl;
 const char *invalid="xyz";
 n=parse(invalid,&stop);std::cout<<n<<":"<<stop<<std::endl;
 return 0;
}
'''
EXPECTED='4294967295:!:rest\nok!\n0:xyz\n'
BAD=[('int f(const char **p){**p=65;return 0;}','E772'),('char *bad(const char *p){return p;}','E1061'),('int f(const char **p){*p=17;return 0;}','E1063'),('const char *bad(){return 42;}','E1062')]
def main():
 OUT.mkdir(exist_ok=True,parents=True);r=dict(sb3=sha((ROOT/'ScratchVM.sb3').read_bytes()),cases=[],passed=False)
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(td)/'build',r['cases'])
  try:
   for name,src in [('main.cpp',MAIN),('parse.h',HEADER),('lib.cpp',LIB)]:
    for dest in [w.files,OUT]:(dest/name).write_text(src,encoding='utf8')
   image=w.build('coff main lib',EXPECTED);(OUT/'Pointers106.exe').write_bytes(image);r['image']=sha(image)
   for src,code in BAD:
    (w.files/'bad.cpp').write_text(src,encoding='utf8');w.build('objcompile bad',error=code)
   link=Workspace(browser,Path(td)/'link',r['cases'])
   try:
    for n in ['main.obj','lib.obj']:(link.files/n).write_bytes((w.files/n).read_bytes())
    assert {p.name for p in link.files.iterdir()}=={'main.obj','lib.obj'}
    assert link.build('objlink main lib',EXPECTED)==image
    r['passed']=True
   finally:link.close()
  finally:
   (OUT/'report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8');w.close();browser.close()
if __name__=='__main__':main()
