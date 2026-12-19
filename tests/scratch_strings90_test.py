"""Compare complete string results against an independent byte-level oracle.
No host compilation or linking. Each case runs identical PE bytes on both paths."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import tempfile,sys,json,ctypes
OUT=ROOT/'out/strings90';OUT.mkdir(parents=True,exist_ok=True)
HEADER='#pragma once\n#include <string>\nstd::string wrap(std::string s);std::string copyText(std::string s);\n'
IMPL='#include "strings.h"\nstd::string wrap(std::string s){return "["+s+"]";}std::string copyText(std::string s){return s;}\n'
CASES=[('short','string s="abcd";cout<<wrap(s)<<endl;','[abcd]\n'),('boundary','string a(254,65);cout<<a+"BC"<<endl;','A'*254+'BC\n'),('long-concat','string a(300,65);string b(400,66);string c=a+b;cout<<c<<endl;','A'*300+'B'*400+'\n'),('two-live-results','string s=copyText("first")+copyText("second");cout<<s<<endl;','firstsecond\n'),('nested','string a(300,65);string b=wrap(wrap(a));cout<<b<<endl;','[['+'A'*300+']]\n'),('loop','for(int i=0;i<20;i++){string x=wrap("ok");cout<<x;}','[ok]'*20),('self-alias','string a(320,97);a=a+"!"+a;cout<<a<<endl;','a'*320+'!'+'a'*320+'\n'),('empty','string s=copyText("");cout<<s<<":"<<wrap("");',':[]')]
CASES.extend([
 ('dead-branch','if(false && copyText("skip")=="skip")return 2;cout<<"ok";','ok'),
 ('taken-branch','if(true && copyText("yes")=="yes")cout<<"ok";','ok'),
 ('branches','for(int i=0;i<20;i++){string v=i%2==0?wrap("a"):copyText("b");cout<<v;}','[a]b'*10),
 ('long-return','string v(1000,90);cout<<copyText(v);','Z'*1000),
 ('discarded','for(int i=0;i<50;i++){copyText("discard");}cout<<"ok";','ok'),
 ('inner-return','string s="Hello";cout<<copyText(wrap(copyText(s)))<<endl;','[Hello]\n'),
])
HEADER+='std::string descend(int depth,std::string text);\n'
IMPL+='std::string descend(int depth,std::string text){if(depth==0)return text;return "<"+descend(depth-1,text)+">";}\n'
CASES.extend([
 ('recursive','cout<<descend(5,"inner")<<endl;','<<<<<inner>>>>>\n'),
 ('branch-loop','for(int i=0;i<8;i++){if(i%2==0 && copyText("x")=="x"){cout<<wrap("y");continue;}cout<<"n";}','[y]n'*4),
 ('three-live','cout<<copyText("1")+wrap("middle")+copyText("tail");','1[middle]tail'),
 ('condition','int n=0;while(n<4 && copyText("x")=="x"){n++;}cout<<n;','4'),
 ('empty-operand','string a="";string b=copyText(a)+copyText(a);cout<<b.size();','0'),
])
def main():
 ctypes.windll.kernel32.SetErrorMode(3);log=[];report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'cases':log}
 target=OUT/('baseline.json' if '--baseline' in sys.argv else 'report.json')
 if '--baseline' in sys.argv and target.exists():raise RuntimeError('original baseline already exists')
 def save():target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(browser,Path(tmp)/'strings',log)
  try:
   (w.files/'strings.h').write_text(HEADER,encoding='utf8');(w.files/'strings.cpp').write_text(IMPL,encoding='utf8')
   for name,body,expected in CASES:
    (w.files/'main.cpp').write_text('#include "strings.h"\n#include <iostream>\nusing namespace std;int main(){'+body+'return 0;}\n',encoding='utf8')
    before=len(log)
    try:w.build('coff main strings',expected)
    except AssertionError:
     if len(log)!=before+1:raise
    row=log[-1];row.update(name=name,source=body,expected=expected)
    print(name,row['passed'],row.get('windows'),len(row.get('stdout','')),len(expected),row.get('vm',[])[3:],flush=True);save()
  finally:w.close();browser.close()
 report['passed']=all(row['passed'] for row in log) and len(log)==len(CASES);save()
 if not report['passed']:sys.exit(1)
if __name__=='__main__':main()
