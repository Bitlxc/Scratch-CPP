from tests.workflow import *
import shutil
SRC=ROOT/'examples/four/upstream'
HARNESS='#include "game.cpp"\n#include "ai.cpp"\n#include "entry.cpp"\n'
import re

def check_game(exe):
 logs=[]
 def session(name,keys):
  r=subprocess.run([str(exe)],input=keys.encode(),capture_output=True,timeout=20)
  text=r.stdout.decode().replace('\r','');assert r.returncode==0,(name,r.returncode,text[-200:]);logs.append(dict(name=name,stdin=keys,stdout=text,exit=r.returncode));return text
 invalid=session('invalid and EOF','abc\n0\n1xyz\n2147483648\n2  \nN\n')
 assert invalid.count('Please enter a number from 1 to 3')==4 and 'AI plays column' in invalid,invalid[:550]
 opening=session('opening','1\ny\n8\n-1\n4\n')
 assert opening.count('Please enter a number from 0 to 7')==2 and 'AI plays column 4.' in opening,opening[:550]
 game=session('easy game','1\ny\n'+'0\n'*8+'n\n')
 if 'Play again?' not in game:
  game=session('easy full game','1\ny\n'+''.join(str(i%8)+'\n' for i in range(64))+'n\n')
 assert 'Play again?' in game and 'AI wins!' in game,game[-350:]
 # Replay exactly the keys consumed before the final prompt, and validate a fresh empty board.
 inputs=game.count('Your move. Enter column');prior=logs[-1]['stdin'].splitlines()[:2+inputs]
 replay=session('rematch','\n'.join(prior)+'\ny\nn\n')
 assert replay.count('Do you want to go first?')==2 and replay.count('AI plays column')>game.count('AI plays column'),replay[-300:]
 rows=re.findall(r'^(?:[.xXoO] ){8}$',game,re.M);assert len(rows)%8==0 and len(rows)>=64
 prev='.'*64
 for n in range(0,len(rows),8):
  grid=''.join(rows[n:n+8]).replace(' ','');diff=[i for i in range(64) if prev[i]!=grid[i].upper()]
  if not n:assert not diff;continue
  assert len(diff)==1 and grid[diff[0]] in 'xo' and prev[diff[0]]=='.'
  i=diff[0];assert i>=56 or prev[i+8]!='.';prev=grid.upper()
 assert any(all(prev[i+step*k]=='O' for k in range(4)) for i in range(64) for step in [1,8,9,7] if i+step*3<64 and (step==8 or (i%8<=4 if step!=7 else i%8>=3)))
 print('PASS gameplay',len(rows)//8-1,'moves',len(logs),'sessions');return logs

def main():
 ctypes.windll.kernel32.SetErrorMode(3)
 with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
  base=Path(tmp).resolve();(base/'out').mkdir();shutil.copytree(SRC/'src',base/'files');h=json.loads((SRC/'source.json').read_text())['sha256']
  for f in (base/'files').iterdir():assert hashlib.sha256(f.read_bytes()).hexdigest()==h['src/'+f.name]
  (base/'files/entry.cpp').write_bytes((SRC/'src/main.cpp').read_bytes());(base/'files/main.cpp').write_text(HARNESS,encoding='utf8');s=Server(base,0);Thread(target=s.serve_forever,daemon=True).start();browser=pw.chromium.launch(channel='msedge');dest=ROOT/'out/original-four';dest.mkdir(exist_ok=True)
  try:
   page=open_editor(browser,s);page.evaluate('vm.setCompilerOptions({enabled:true})');r=run(page,base,'upstream',None,None,None)
  finally:
   if (base/'out/trace.json').exists():
    trace=(base/'out/trace.json').read_text(encoding='utf8');(dest/'trace.json').write_text(trace,encoding='utf8');v=json.loads(trace);i=v['游标'];print(v['状态'],v['Token'][i-8:i+8]);
   browser.close();s.shutdown()
  exe=base/'out/main.exe';r['sessions']=check_game(exe);r['source']=h;r['includes']=v['已读文件'];r['compiler_enabled']=True
  for a,b in [(exe,'ConnectFour.exe'),(base/'files/main.s','game.s'),(SRC/'LICENSE','LICENSE')]:shutil.copyfile(a,dest/b)
  assert hashlib.sha256((dest/'ConnectFour.exe').read_bytes()).hexdigest()==r['sha256']
  (dest/'report.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf8');print(r['bytes'],r['sha256'])
if __name__=='__main__':main()
