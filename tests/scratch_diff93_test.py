"""Deterministic differential run: x64 program vs Python list, one shared EXE per seed."""
from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
from pathlib import Path
import sys, tempfile,json,random,ctypes,time,subprocess
OUT=ROOT/'out/diff93';OUT.mkdir(exist_ok=True,parents=True)
HEADER='#pragma once\n#include <string>\n#include <vector>\nusing Rows=std::vector<std::string>;\nvoid change(Rows& items,int op,int a,int b,std::string value);\n'
OPS='''#include "rows.h"
void change(Rows& items,int op,int a,int b,std::string value){
 if(op==0)items.push_back(value);
 else if(op==1)items.insert(items.begin()+a,value);
 else if(op==2)items.erase(items.begin()+a);
 else if(op==3)items.erase(items.begin()+a,items.begin()+b);
 else if(op==4)items[a]=value;
 else if(op==5)items.push_back(items[a]);
 else if(op==6)items.insert(items.begin()+b,items[a]);
 else if(op==7)items.pop_back();
 else if(op==8)items.clear();
 else if(op==9)items.reserve(a);
 else if(op==10)items[a]=items[b];
}
'''
MAIN='''#include "rows.h"
#include <iostream>
using namespace std;
int main(){
 Rows items;int n=0;cin>>n;
 for(int i=0;i<n;i++){
  int op=0;int a=0;int b=0;cin>>op>>a>>b;cin.ignore();string value;getline(cin,value);
  change(items,op,a,b,value);
  cout<<items.size()<<":";
  for(int j=0;j<items.size();j++)cout<<items[j]<<"|";
  cout<<endl;
 }
 return 0;
}
'''
def make(seed,n):
 rng=random.Random(seed);items=[];expected=[];rows=[]
 for i in range(n):
  m=len(items);choices=[0,1,3,9]+([2,4,5,6,7,8,10] if m else [])
  if m>22:choices=[2,3,7,8]
  op=0 if i<9 else 6 if i==9 else rng.choice(choices)
  a=rng.randrange(max(m,1));b=rng.randrange(max(m,1));v=rng.choice(['','two words','A','a','42','中文','a'*301,'Q'+str(i)])
  if op==0:items.append(v)
  elif op==1:a=rng.randrange(m+1);items.insert(a,v)
  elif op==2:items.pop(a)
  elif op==3:a,b=sorted([rng.randrange(m+1),rng.randrange(m+1)]);del items[a:b]
  elif op==4:items[a]=v
  elif op==5:items.append(items[a])
  elif op==6:b=rng.randrange(m+1);items.insert(b,items[a])
  elif op==7:items.pop()
  elif op==8:items.clear()
  elif op==9:a=rng.randint(1,55)
  elif op==10:items[a]=items[b]
  rows.append(f'{op} {a} {b}\n{v}\n');expected.append(str(len(items))+':'+''.join(val+'|' for val in items)+'\n')
 return str(n)+'\n'+''.join(rows),''.join(expected),rows

def main():
 ctypes.windll.kernel32.SetErrorMode(3);result={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'runs':[],'passed':False};target=OUT/'report.json'
 def save():target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 with tempfile.TemporaryDirectory(dir=OUT) as tmp,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(tmp)/'vectors',[])
  try:
   for f,s in [('rows.h',HEADER),('main.cpp',MAIN),('ops.cpp',OPS)]:
    (w.files/f).write_text(s,encoding='utf8');(OUT/f).write_text(s,encoding='utf8')
   image=w.build('coff main ops','',0,stdin='0\n');result['image']=sha(image);(OUT/'Rows.exe').write_bytes(image)
   for seed in [7,19,42,93,187,257,4096,65537]:
    stdin,expected,ops=make(seed,64);t=time.monotonic()
    w.ev("async()=>{lab.set('status','idle');await lab.start(lab.get('image'))}")
    w.page.wait_for_function("lab.get('load')===''&&['fault','exited','input'].includes(lab.get('status'))",timeout=30000)
    assert w.ev("lab.get('image')")==image.hex();w.ev('s=>lab.feed(s,true)',stdin)
    native=subprocess.run([str(w.exe)],input=stdin.encode(),cwd=w.exe.parent,capture_output=True,timeout=6)
    w.page.wait_for_function("['fault','exited'].includes(lab.get('status'))",timeout=48000)
    status,code,output,err,mem,handles,steps=w.ev("[lab.get('status'),lab.get('exitCode'),lab.get('output'),lab.get('error'),lab.list('alloc').length,lab.list('handles').length,lab.get('steps')]")
    actual=native.stdout.decode('utf8','replace').replace('\r\n','\n');ok=actual==expected==output and native.returncode==code==mem==handles==0 and not err and not native.stderr and status=='exited'
    row=dict(seed=seed,n=len(ops),seconds=round(time.monotonic()-t,3),steps=steps,expected=sha(expected.encode()),native=sha(actual.encode()),vm=sha(output.encode()),windows=native.returncode,exitCode=code,error=err,status=status,alloc=mem,handles=handles,passed=ok)
    result['runs'].append(row);print(seed,ok,steps,mem,handles,len(expected),len(actual),len(output),flush=True)
    if not ok:
     for k,v in [('input',stdin),('expected',expected),('windows',actual),('vm',output)]: (OUT/f'{seed}-{k}.txt').write_bytes(v.encode())
     for k,v in [('windows',actual),('vm',output)]:
      first=next((i for i,(left,right) in enumerate(zip(expected.splitlines(),v.splitlines())) if left!=right),min(len(v.splitlines()),len(ops)));row[k+'_diff']=first;print(k,first,repr(ops[first][:90]) if first<len(ops) else 'end',flush=True)
     save();break
    save()
   result['passed']=len(result['runs'])==8 and all(c['passed'] for c in result['runs'])
  finally:
   result['builds']=[{'command':r['command'],'status':r['status'],'passed':r['passed']} for r in w.log];save();w.close();b.close()
 if not result['passed']:sys.exit(1)
if __name__=='__main__':main()
