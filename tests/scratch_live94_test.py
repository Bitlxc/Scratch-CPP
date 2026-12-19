"""Inspect the live heap only at deterministic input barriers, not after exit alone."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import json,ctypes,tempfile,subprocess
OUT=ROOT/'out/heap94';OUT.mkdir(parents=True,exist_ok=True)
SRC='''#include <iostream>
#include <string>
#include <vector>
using namespace std;
int main(int argc,char** argv){
 int step=0;
 string first(135,65);string middle(215,66);string last(345,67);
 vector<string> rows;
 rows.push_back(first);rows.push_back(middle);rows.push_back(last);
 cin>>step;
 rows.erase(rows.begin()+1);cin>>step;
 rows.insert(rows.begin()+1,first);cin>>step;
 for(int i=0;i<20;i++){string transient(76,90);rows.push_back(transient);}
 cin>>step;
 rows.erase(rows.begin()+3,rows.end());cin>>step;
 cout<<argv[1]<<":"<<rows[0]<<":"<<rows[1]<<":"<<rows[2]<<endl;
 rows.clear();cin>>step;
 return 0;
}
'''
def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 result={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'passed':False,'barriers':[]}
 def save(): (OUT/'live.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'live',[])
  try:
   (w.files/'main.cpp').write_text(SRC,encoding='utf8');(w.files/'project.txt').write_text('coff main\n');w.page.locator('#vm-args').fill('["check"]');w.ev("()=>{lab.vars['v状态'].value='pending';vm.greenFlag()}")
   w.page.wait_for_function("/^失败/.test(lab.vars['v状态'].value)||(/^成功/.test(lab.vars['v状态'].value)&&lab.get('load')===''&&['input','fault','exited'].includes(lab.get('status')))",timeout=40000)
   result['compiler']=w.ev("lab.vars['v状态'].value");save();assert result['compiler'].startswith('成功'),result['compiler']
   exe=w.exe.read_bytes();assert exe.hex()==w.ev("lab.get('image')");result['image']=sha(exe)
   expect='check:'+('A'*135)+':'+('A'*135)+':'+('C'*345)+'\n'
   proc=subprocess.run([str(w.exe),'check'],cwd=w.exe.parent,input=b'1\n2\n3\n4\n5\n6\n',capture_output=True,timeout=5);assert proc.returncode==0 and proc.stdout.decode().replace('\r\n','\n')==expect and not proc.stderr
   result['windows']=proc.returncode
   for i in range(7):
    state=w.ev("()=>({status:lab.get('status'),code:lab.get('exitCode'),err:lab.get('error'),heap:lab.get('heap'),args:lab.get('argData')+lab.list('argBytes').length,alloc:lab.list('alloc').slice(),sizes:lab.list('sizes').slice(),free:lab.list('freeP').slice(),lengths:lab.list('freeN').slice(),handles:lab.list('handles').length,at:lab.get('inputAt')})")
    result['barriers'].append(state);save();assert state['status']==('input' if i<6 else 'exited') and not state['err'] and not state['handles'],state
    assert len(state['alloc'])==len(state['sizes']) and len(state['free'])==len(state['lengths'])
    spans=sorted([(p,n,'live') for p,n in zip(state['alloc'],state['sizes'])]+[(p,n,'free') for p,n in zip(state['free'],state['lengths'])]);pos=(state['args']+15)//16*16;prev=None
    for p,n,k in spans:
     assert p==pos and p%16==0 and n>0 and n%16==0 and not (k==prev=='free'),(i,p,n,k,pos,prev)
     pos+=n;prev=k
    assert pos==state['heap'] and prev!='free',(i,pos,state['heap'],prev)
    print(i,state['status'],len(state['alloc']),len(state['free']),state['heap'],flush=True)
    if i<6:
     w.ev('s=>lab.feed(s,false)',str(i+1)+'\n');w.page.wait_for_function("old=>lab.get('status')==='fault'||lab.get('status')==='exited'||(lab.get('status')==='input'&&lab.get('inputAt')>old)",arg=state['at'],timeout=18000)
   assert not state['alloc'] and not state['free'] and state['code']==0 and expect==w.ev("lab.get('output')")
   result['output_sha256']=sha(expect.encode());result['passed']=True
  finally:w.close();b.close();save()
if __name__=='__main__':main()
