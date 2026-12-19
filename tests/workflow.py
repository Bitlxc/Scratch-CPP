from tests.debug import open_editor, Server, Thread, sync_playwright, ROOT
from pathlib import Path
import sys, tempfile, json, hashlib, subprocess, ctypes, struct

DEMO='helloworld\nsum=55\nfactorial=120\n3 2 1 \nmath=34\n'
def cpp(body):return '#include <iostream>\nusing namespace std;\nint main(){'+body+'}'
TESTS=[('demo',(ROOT/'examples/demo.cpp').read_text(encoding='utf-8-sig'),DEMO,0),
 ('hello','#include <iostream>\nint main(){std::cout << "helloworld" << std::endl;return 0;}','helloworld\n',0),
 ('nested',cpp('int s=0; for(int i=1;i<=4;i++){for(int j=1;j<=i;j++){s+=i*j;}} cout<<s;'),'65',0),
 ('signed',cpp('cout << -17/5 << "," << -17%5 << "," << 6+3*7 << "," << (6+3)*7; return 27;'),'-3,-2,27,63',27),
 ('shadow',cpp('int A=4; int a=8; {int A=23;cout<<A;} cout<<","<<A<<","<<a;'),'23,4,8',0),
 ('branch',cpp('int i=0;while(i<7){if(i%2==0) cout<<i; else cout<<"-"; i++;}'),'0-2-4-6',0),
 ('utf8',cpp('cout << "你好 100%\\n" << "\\\"ok\\\"";'),'你好 100%\n"ok"',0),
 ('operators',cpp('int a=20; a/=3; a%=4; a-=1; cout<<a<<(1!=0)<<(1>=2)<<(!1)<<(6<7)<<(7<=7);'),'110011',0),
 ('large',cpp('int x=0;'+'x+=2;'*160+'cout<<x;'),'320',0),
 ('bad-var',cpp('y=1;'),None,'未声明'),('bad-token',cpp('int x=4 cout<<x;'),None,'需要'),('bad-string',cpp('cout<<"bad;'),None,'字符串未闭合')]
def run(page,base,name,src,expected,rc):
 path=base/'out/main.exe';before=path.read_bytes() if path.exists() else None
 if src is not None:(base/'files/main.cpp').write_bytes(src.encode())
 page.evaluate("vm.runtime.getTargetForStage().variables['v状态'].value='等待'")
 page.locator('img[class*="green-flag_green-flag"]').first.click(timeout=5000)
 page.wait_for_function("/^(成功|失败)/.test(vm.runtime.getTargetForStage().variables['v状态'].value)",timeout=18000)
 state=page.evaluate('Object.fromEntries(Object.values(vm.runtime.getTargetForStage().variables).map(v=>[v.name,v.value]))')
 if src is None:(base/'out/trace.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if expected is None and src is not None:
  assert rc in state['错误'] and before==(path.read_bytes() if path.exists() else None),state['状态'];return dict(case=name,rejected=state['错误'])
 if state['错误']:raise RuntimeError(state['错误'])
 if state.get('任务')=='compile':
  assert before==(path.read_bytes() if path.exists() else None)
  print('Object only:',state['项目模块']);return dict(case=name,objects=state['项目模块'])
 data=path.read_bytes();assert bytes.fromhex(state['EXE'])==data,'Disk mismatch'
 text_offset=struct.unpack_from('<I',data,struct.unpack_from('<I',data,60)[0]+24+240+40+20)[0]
 assert data[:2]==b'MZ' and data[64:70]==b'PE\0\0d\x86' and data[text_offset:text_offset+state['代码长度']]==bytes.fromhex(''.join(map(str,state['机器码'])))
 d=dict(case=name,bytes=len(data),code=state['代码长度'],scratch_equal=True,sha256=hashlib.sha256(data).hexdigest())
 if src is not None or '--run' in sys.argv:
  r=subprocess.run([str(path)],capture_output=True,timeout=5);out=r.stdout.decode('utf-8').replace('\r\n','\n');d.update(stdout=out,exit=r.returncode)
  if expected is not None:assert (out,r.returncode)==(expected,rc),d
 return d

def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 test='--test' in sys.argv
 with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
  base=Path(tmp).resolve() if test else ROOT
  for dir_ in ['files','out']:(base/dir_).mkdir(exist_ok=True)
  s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');page=open_editor(browser,s);result=[]
  try:
   for case in TESTS if test else [('main',None,None,None)]:
    d=run(page,base,*case);result.append(d);print('PASS',case[0],d.get('bytes',''),d.get('exit',''),d.get('stdout',d.get('rejected','')),flush=True)
   if test:assert len(set(r['sha256'] for r in result if 'sha256' in r))==9
   else:
    page.wait_for_timeout(300);page.screenshot(path=str(ROOT/'editor.png'))
   (ROOT/'out'/('tests.json' if test else 'build.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
  finally:browser.close();s.shutdown()
if __name__=='__main__':main()
