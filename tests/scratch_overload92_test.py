"""Overload ABI probes. Observe symbols before deciding whether execution is appropriate."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from tests.scratch_abi91_test import symbols
from pathlib import Path
import tempfile,sys,json
OUT=ROOT/'out/abi92';OUT.mkdir(parents=True,exist_ok=True)
PREFIX='#include <string>\n#include <vector>\nusing Rows=std::vector<std::string>;\n'
CASES=[('ref-first','int inspect(std::string &a,int b); int inspect(int a,std::string &b);','std::string s="a"; return inspect(s,4);'),('ref-second','int inspect(std::string &a,int b); int inspect(int a,std::string &b);','std::string s="a"; return inspect(4,s);'),('literal-v-int','int inspect(std::string &a); int inspect(int a);','return inspect(4);'),('text-value','int inspect(std::string &a,int b); int inspect(std::string a,char b);',"return inspect(\"x\",'y');"),('const-temp','int inspect(const std::string &a);','return inspect("abc");'),('reject-const-rows','int inspect(Rows &r); int bridge(const Rows &v){return inspect(v);}','return 0;')]
RUNTIME=[
 ('ref-first','int inspect(std::string &a,int b){a+="!";return b;} int inspect(int a,std::string &b){return 0;}','std::string s="a";int n=inspect(s,4);std::cout<<s;return n;','a!',4),
 ('ref-second','int inspect(std::string &a,int b){return 0;} int inspect(int a,std::string &b){b+="?";return a;}','std::string s="a";int n=inspect(4,s);std::cout<<s;return n;','a?',4),
 ('literal-v-int','int inspect(std::string &a){return 0;}int inspect(int a){return a;}','return inspect(4);','',4),
 ('text-value','int inspect(std::string &a,int b){return 0;}int inspect(std::string a,char b){return a.size();}',"return inspect(\"x\",'y');",'',1),
 ('const-temp','int inspect(const std::string &a){return a.size();}','return inspect("abc");','',3),
 ('nested','int inner(const std::string &s){return s.size();}int outer(std::string& a,int b,const std::string& c){a+=c;return b;}','std::string s="begin";int n=outer(s,inner("abc"),"!");std::cout<<s;return n;','begin!',3),
 ('two-references','int touch(std::string& a,std::string& b){a+="A";b+="B";return b.size();}','std::string x="x";int n=touch(x,x);std::cout<<x;return n;','xAB',3),
 ('later-call','int inner(const std::string& a){return a.size();}int inspect(const std::string& a,int b){return a.size()+b;}','return inspect("ab",inner("xyz"));','',5),
]
def main():
 baseline='--baseline' in sys.argv;report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[],'passed':False};target=OUT/('baseline.json' if baseline else 'report.json')
 if baseline and target.exists():raise RuntimeError('baseline already recorded')
 with tempfile.TemporaryDirectory(dir=OUT) as d,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(d)/'probe',[])
  try:
   for name,decl,body in CASES:
    (w.files/'probe.cpp').write_text(PREFIX+decl+'\nint main(){'+body+'}',encoding='utf8')
    before=len(w.log)
    try:w.build('objcompile probe')
    except AssertionError:
     if len(w.log)!=before+1 or not w.log[-1]['error']:raise
    entry=w.log[-1];ok=entry['passed'];row={'case':name,'status':entry['status'],'decl':decl,'body':body,'compiled':ok}
    if ok:row['symbols']=symbols((w.files/'probe.obj').read_bytes())
    row['passed']=not ok and 'const' in entry['error'] if name.startswith('reject-') else ok
    report['cases'].append(row);print(name,row['passed'],row.get('symbols',entry['status']),flush=True)
   if not baseline and all(c['passed'] for c in report['cases']):
    report['runtime']=[]
    for label,implementation,body,out,code in RUNTIME:
     (w.files/'entry.cpp').write_text(PREFIX+'#include <iostream>\n'+implementation+'\nint main(){'+body+'}',encoding='utf8')
     w.build('coff entry',out,code);report['runtime'].append(dict(name=label,**w.log[-1]))
  finally:w.close();b.close();target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 report['passed']=all(c['passed'] for c in report['cases']);target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if not report['passed']:sys.exit(1)
if __name__=='__main__':main()
