from tests.scratch_multi88_test import Workspace,ROOT,sha,sync_playwright
import tempfile,json,ctypes,time,sys
from pathlib import Path
OUT=ROOT/'out/heap94';OUT.mkdir(exist_ok=True,parents=True)
# Equal sized repeated frees should not cost a growing scan. Neighbouring blocks
# should also be reusable for a larger allocation without exhausting the arena.
CASES=[('fixed', 'for(int i=0;i<n;i++){string a(40,65);sum+=a.size();}',40),('mixed', 'for(int i=0;i<n;i++){string a(48,65);string b(120,66);sum+=a.size()+b.size();}',168),('adjacent','for(int i=0;i<n;i++){{string a(32,65);string b(64,66);sum+=a.size()+b.size();}string c(96,67);sum+=c.size();}',192),('vector','for(int i=0;i<n;i++){vector<string> a;a.push_back("abc");a.push_back("def");a.clear();sum+=a.size()+1;}',1)]
def main():
 ctypes.windll.kernel32.SetErrorMode(3);report={'sb3':sha((ROOT/'ScratchVM.sb3').read_bytes()),'cases':[],'passed':False};path=OUT/('before.json' if '--baseline' in sys.argv else 'report.json')
 if path.exists() and '--baseline' in sys.argv:raise RuntimeError('baseline exists')
 def save():path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
 with tempfile.TemporaryDirectory(dir=OUT) as td,sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe');w=Workspace(b,Path(td)/'heap',[])
  try:
   for name,body,unit in CASES:
    src='#include <vector>\n#include <string>\n#include <iostream>\nusing namespace std;int main(){int n=0;cin>>n;int sum=0;'+body+'cout<<sum<<endl;return 0;}'
    (w.files/'main.cpp').write_text(src,encoding='utf8');entry={'name':name,'source':src,'runs':[]};report['cases'].append(entry)
    raw=w.build('coff main',str(4*unit)+'\n',stdin='4\n');entry['image']=sha(raw);(OUT/(name+'.exe')).write_bytes(raw)
    for n in (64,256,768):
     import subprocess
     data=str(n)+'\n';expect=str(n*unit)+'\n';native=subprocess.run([str(w.exe)],cwd=w.exe.parent,input=data.encode(),capture_output=True,timeout=6);assert native.returncode==0 and native.stdout.decode().replace('\r\n','\n')==expect and not native.stderr
     w.ev("async()=>{lab.set('status','idle');await lab.start(lab.get('image'))}");w.page.wait_for_function("lab.get('load')===''&&lab.get('status')==='input'",timeout=25000);assert w.ev("lab.get('image')")==raw.hex();start=time.perf_counter();w.ev('s=>lab.feed(s,true)',data);w.page.wait_for_function("['exited','fault'].includes(lab.get('status'))",timeout=55000,polling=20);elapsed=time.perf_counter()-start
     row=w.ev("()=>({status:lab.get('status'),error:lab.get('error'),code:lab.get('exitCode'),output:lab.get('output'),alloc:lab.list('alloc').length,handles:lab.list('handles').length,heap:lab.get('heap'),steps:lab.get('steps'),free:lab.list('freeN').length,zero:lab.list('freeN').filter(x=>x===0).length,freeBytes:lab.list('freeN').reduce((a,b)=>a+Number(b),0)})")
     row.update(n=n,seconds=round(elapsed,4),expected=expect,windows=native.returncode);row['correct']=row['status']=='exited' and row['code']==row['alloc']==row['handles']==0 and row['output']==expect and not row['error'];entry['runs'].append(row);print(name,n,row['correct'],row['seconds'],row['free'],row['zero'],row['heap'],flush=True);save()
     assert row['correct']
     if '--baseline' not in sys.argv:
      assert row['free']==row['zero']==row['freeBytes']==0 and row['heap']==1048576,row
  finally:w.close();b.close();save()
 report['passed']=len(report['cases'])==len(CASES) and all(len(c['runs'])==3 and all(r['correct'] for r in c['runs']) for c in report['cases']);save()
if __name__=='__main__':main()
