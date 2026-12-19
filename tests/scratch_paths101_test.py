"""Two distinct same-name headers, a sibling include after returning, and once aliases."""
from pathlib import Path
import tempfile,json
from tests.scratch_multi88_test import ROOT,Workspace,sha,sync_playwright
OUT=ROOT/'out/paths101'
inputs={
 'main.cpp':'#include <iostream>\n#include "src/sub/start.h"\n#include "src/sub/../../share/config.h"\nint main(){std::cout<<first()+second()+third()<<std::endl;return 0;}\n',
 'src/sub/start.h':'#include "../../share/config.h"\n#include "./config.h"\n#include "../extra.h"\n',
 'share/config.h':'#pragma once\nint first(){return 40;}\n',
 'src/sub/config.h':'#pragma once\nint second(){return 2;}\n',
 'src/extra.h':'int third(){return 5;}\n',
 'config.h':'#error wrong header\n'}
def main():
 OUT.mkdir(exist_ok=True,parents=True)
 result={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[],'passed':False}
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'build',result['cases'])
  try:
   for n,text in inputs.items():
    p=w.files/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf8')
   image=w.build('coff main','47\n');(OUT/'Paths101.exe').write_bytes(image)
   for newline in [chr(10),chr(13)+chr(10)]:
    splice=chr(92)+newline
    source=('#include <iostream>'+newline+'#define N (40 + '+splice+' 2)'+newline+
            '#if 0'+newline+'#error disabled'+newline+'#elif (N == 42) '+splice+' && '+splice+' defined(N)'+newline+
            'int main(){std::cout<<N<<std::endl;return 0;}'+newline+'#else'+newline+'#error incorrect branch'+newline+'#endif'+newline)
    (w.files/'continued.cpp').write_bytes(source.encode())
    w.build('coff continued','42\n')
   for name,error in [('../outside.h','E1011'),('/header.h','E1010')]:
    (w.files/'bad.cpp').write_text('#include "'+name+'"\nint main(){return 0;}',encoding='utf8');w.build('coff bad',error=error)
   result['passed']=True
  finally:
   (OUT/'report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');w.close();b.close()
if __name__=='__main__':main()
