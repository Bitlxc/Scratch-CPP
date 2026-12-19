"""Validate nested scopes, typed overloads and diagnostics using the same PE on Windows and the block VM."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright,inspect_obj
from pathlib import Path
import json,tempfile,ctypes
OUT=ROOT/'out/nested97';OUT.mkdir(parents=True,exist_ok=True)
header='''#ifndef TYPES97_H
#define TYPES97_H
struct Left {struct Level {enum Type {LOW=3, HIGH, LAST=20};};};
struct Right {struct Level {enum Type {LOW=3, HIGH};};};
struct Color {struct Palette {enum class Code : int {RED=9, GREEN};};};
int mapLevel(Left::Level::Type x);
int mapLevel(Right::Level::Type x);
int forward(Left::Level::Type x);
int paint(Color::Palette::Code x);
#endif
'''
main='''#include <iostream>
#include "types97.h"
int main(){
 std::cout<<mapLevel(Left::Level::HIGH)<<std::endl;
 std::cout<<mapLevel(Right::Level::Type::HIGH)<<std::endl;
 std::cout<<forward(Left::Level::LAST)<<std::endl;
 std::cout<<paint(Color::Palette::Code::GREEN)<<std::endl;
 return 0;
}
'''
lib='''#include "types97.h"
int mapLevel(Left::Level::Type x){return x+100;}
int mapLevel(Right::Level::Type x){return x+200;}
int forward(Left::Level::Type x){return mapLevel(x);}
int paint(Color::Palette::Code x){switch(x){case Color::Palette::Code::GREEN:return 30;default:return 0;}}
'''
reject=[('struct X{struct A{};struct A{};};','E971'),('struct X{enum E{A,A};};','E975'),('struct X{enum E{A=2147483647,B};};','E974'),('int f(){return Color::Palette::GREEN;}','E977'),('int f(){return Left::Level::MISSING;}','E977'),('int f(){return forward(Right::Level::LOW);}','无匹配重载')]
def run():
 ctypes.windll.kernel32.SetErrorMode(3)
 result={'passed':False,'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[]}
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'build',result['cases'])
  try:
   for f,text in [('types97.h',header),('main.cpp',main),('lib.cpp',lib)]:
    (w.files/f).write_text(text,encoding='utf8');(OUT/f).write_text(text,encoding='utf8')
   image=w.build('coff main lib','104\n204\n120\n30\n');(OUT/'Nested97.exe').write_bytes(image);result['image']=sha(image)
   result['objects']={n:inspect_obj((w.files/(n+'.obj')).read_bytes()) for n in ('main','lib')}
   for src,error in reject:
    (w.files/'reject.cpp').write_text('#include "types97.h"\n'+src+'int main(){return 0;}',encoding='utf8');w.build('coff reject',error=error)
   result['passed']=True
  finally:
   (OUT/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');w.close();b.close()
if __name__=='__main__':run()
